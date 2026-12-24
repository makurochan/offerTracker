<script setup>
import { computed, onUnmounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { api } from '../api'
import { toast } from '../toast'
import { confirmDialog } from '../confirm'
import { aiProviderName, formatDateTime, formatSalary, scoreColor } from '../constants'
import { hourlyPay } from '../hourlyPay'
import CiteText from './CiteText.vue'
import ResearchChat from './ResearchChat.vue'
import ResearchLog from './ResearchLog.vue'

// benchmark: the card shows the settings' benchmark company (which need not be an offer) instead of offer's
const props = defineProps({ offer: { type: Object, required: true }, benchmark: { type: Boolean, default: false } })
const { t, te } = useI18n()

const meta = ref(null)
const report = ref(null)
const running = ref(false)
const loaded = ref(false) // the button stays disabled until we know whether a run is already going
const job = ref(null)
const runs = ref([])
const logRun = ref(null) // run id shown in the log dialog; null = closed
const progress = ref(0) // never moves backwards, though the backend estimate can
const runCalls = ref(null) // AI calls of the run behind the current report, loaded when its section is opened
const liveCalls = ref([]) // AI calls of the running job, merged across polls (finished ones are sent in full once)
let poller

// status text comes from the backend as a code + params; without a translation the bare code is shown (as in api.js)
function backendText(code, params) {
  if (!code) return ''
  const key = `backend.${code}`
  return te(key) ? t(key, params ?? {}) : code
}

// the AI named in the report's texts: the one that wrote it, not the one chosen now
const reportAi = computed(() => aiProviderName(report.value?.model))
// the research endpoints, either of this offer or of the benchmark company
const src = computed(() => props.benchmark
  ? {
      get: () => api.getBenchmarkResearch(),
      run: () => api.runBenchmarkResearch(),
      clear: () => api.clearBenchmarkResearch(),
      status: (known) => api.benchmarkResearchStatus(known),
      runs: () => api.benchmarkResearchRuns(),
      live: (callId) => api.benchmarkResearchLiveCall(callId),
    }
  : {
      get: () => api.getResearch(props.offer.id),
      run: () => api.runResearch(props.offer.id),
      clear: () => api.clearResearch(props.offer.id),
      status: (known) => api.researchStatus(props.offer.id, known),
      runs: () => api.researchRuns(props.offer.id),
      live: (callId) => api.researchLiveCall(props.offer.id, callId),
    })

const CONFIDENCE_KEYS = ['high', 'medium', 'low']
// the model writes "unknown" in the request language, so the sentinel check covers all three
const UNKNOWN_VALUES = ['未知', 'Unknown', '不明']

// bumped when another offer is shown or the card goes away: a look under way for the one before ends quietly
let gen = 0

async function load() {
  clearTimeout(poller)
  gen++
  loaded.value = false
  running.value = false
  try {
    let status
    ;[meta.value, report.value, status, runs.value] = await Promise.all([
      meta.value ?? api.researchMeta(),
      src.value.get(),
      src.value.status(),
      // the log list is optional: its failure must not hide a running job
      src.value.runs().catch(() => []),
    ])
    runCalls.value = null
    liveCalls.value = []
    progress.value = 0
    if (status.running) follow(status)
    else await followBatch()
    loaded.value = true
  } catch (e) {
    toast(e.message, 'err')
  }
}
watch(() => [props.offer.id, props.offer.company], load, { immediate: true })
onUnmounted(() => {
  gen++
  clearTimeout(poller)
})

// research runs in the background for a few minutes; poll its stage until it ends
function mergeCalls(calls) {
  if (!calls) return
  const old = new Map(liveCalls.value.map((c) => [c.id, c]))
  // calls the page already holds in full come back without reasoning / content: keep ours
  liveCalls.value = calls.map((c) => ('content' in c ? c : { ...old.get(c.id), ...c }))
}

function follow(status) {
  job.value = status
  running.value = status.running
  if (!status.running) return
  mergeCalls(status.calls)
  progress.value = Math.max(progress.value, status.progress ?? 0)
  poller = setTimeout(async () => {
    try {
      const known = liveCalls.value.filter((c) => c.done && 'content' in c).map((c) => c.id)
      const next = await src.value.status(known)
      if (!next.running) {
        running.value = false
        job.value = null
        liveCalls.value = []
        runs.value = await src.value.runs().catch(() => runs.value)
        if (next.error) return toast(backendText(next.error.code, next.error.params), 'err')
        report.value = await src.value.get()
        runCalls.value = null
        toast(t('researchCard.done'))
      } else {
        follow(next)
      }
    } catch (e) {
      running.value = false
      toast(e.message, 'err')
    }
  }, 1500)
}

// the company may be researched by the background queue (batch or automatic research) instead of this page:
// follow that run's stage until the queue moves on, then load its report. Returns whether it is being followed.
async function followBatch() {
  const company = props.offer.company
  const g = gen
  const b = await api.batchResearchStatus().catch(() => null)
  if (g !== gen) return false
  if (!b?.running || !company || b.current !== company) return false
  job.value = { running: true, batch: true, code: b.code, params: b.params, done: b.params?.done ?? 0, total: b.params?.total ?? 0 }
  running.value = true
  clearTimeout(poller)
  poller = setTimeout(async () => {
    try {
      const next = await api.batchResearchStatus()
      if (g !== gen) return
      if (next.running && next.current === company) return followBatch()
      running.value = false
      job.value = null
      runs.value = await src.value.runs().catch(() => runs.value)
      if (g !== gen) return
      const err = next.errors?.find((x) => x.company === company)
      if (err) return toast(backendText(err.code, err.params), 'err')
      const got = await src.value.get()
      if (g !== gen) return
      report.value = got
      runCalls.value = null
      toast(t('researchCard.done'))
    } catch (e) {
      if (g !== gen) return
      running.value = false
      toast(e.message, 'err')
    }
  }, 1500)
  return true
}

async function run() {
  if (running.value) return
  running.value = true // disable the button at once, before the server answers
  job.value = null
  liveCalls.value = []
  progress.value = 0
  try {
    follow(await src.value.run())
  } catch (e) {
    // already running (started in another tab, before a reload, or by the research queue): show that run's progress instead
    if (e.status === 409) {
      const status = await src.value.status().catch(() => ({ running: false }))
      if (status.running) return follow(status)
      if (await followBatch()) return
      running.value = false
      return toast(t('researchCard.busy'), 'err')
    }
    running.value = false
    toast(e.message, 'err')
  }
}

// empties the report (the AI records stay); offers of the same company share it, so the dialog names the company
async function clear() {
  const company = report.value?.company ?? props.offer.company
  if (!(await confirmDialog(t('researchCard.clear.confirm', { company }), { title: t('researchCard.clear.title'), okText: t('researchCard.button.clear'), danger: true }))) return
  try {
    await src.value.clear()
    report.value = null
    runCalls.value = null
    toast(t('researchCard.clear.done'))
  } catch (e) {
    toast(e.message, 'err')
  }
}

const jobText = computed(() => {
  const j = job.value
  if (!j) return t('researchCard.investigating')
  const stage = backendText(j.code, j.params) || t('researchCard.investigating')
  return j.total ? `${stage} ${j.done}/${j.total}` : stage
})
// m:ss
const clock = (s) => (s == null ? '—' : `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')}`)
const liveDone = computed(() => liveCalls.value.filter((c) => c.done).length)
const loadLivePrompt = async (c) => (await src.value.live(c.id)).messages

async function loadRunCalls(e) {
  if (!e.target.open || runCalls.value || !report.value?.run_id) return
  try {
    runCalls.value = (await api.researchRun(report.value.run_id)).calls
  } catch (err) {
    toast(err.message, 'err')
  }
}

const sources = computed(() => report.value?.sources ?? [])
const usedSources = computed(() => sources.value.filter((s) => s.used))
// an offer from a division: the numbers that come from the legal entity or its other divisions (mark_reference in research.py)
const reference = computed(() => {
  const r = report.value?.reference
  return r?.fields?.length ? r : null
})
const isReference = (...fields) => fields.some((f) => reference.value?.fields.includes(f))
const REFERENCE_LABELS = { 'housing.allowance_amount': 'research.check_allowance_amount_housing' }
const referenceNote = computed(() => reference.value && t('researchCard.reference.note', {
  legal: reference.value.legal,
  division: reference.value.division,
  items: reference.value.fields.map((f) => {
    const [part, key] = f.split('.')
    return backendText(REFERENCE_LABELS[f] ?? `research.${part === 'metrics' ? 'metric' : 'check'}_${key}`)
  }).join(t('researchCard.reference.separator')),
}))
// where the monthly pay / the bonus come from (PAY_TIERS in research.py): the last three only stand in for a 初任給 the
// company does not publish; numbers from other web pages carry no tag
const REFERENCE_TIERS = ['message', 'midcareer', 'review']
const tierTag = (tier) => (tier && tier !== 'web' ? tier : null)
const tierClass = (tier) => (REFERENCE_TIERS.includes(tier) ? 'ref' : 'data')
const paySource = computed(() => {
  const r = report.value
  return r?.pay_source_code ? backendText(r.pay_source_code, { provider: reportAi.value, ...r.pay_source_params }) : ''
})
const housingRows = computed(() => rows(meta.value?.housing_fields, report.value?.housing, t('researchCard.housingMissing')))
const DISPATCH_TONE = { true: 'bad', false: 'good', null: 'unknown' }
const dispatch = computed(() => report.value?.dispatch ?? null)
// dispatch.type is stored in Chinese (see DISPATCH_TYPES in research.py); meta lists each value with its code
const dispatchType = computed(() => {
  const type = dispatch.value?.type
  const hit = meta.value?.dispatch_types?.find((d) => d.value === type)
  return hit ? backendText(hit.code) : type
})
const confidence = computed(() => {
  const c = report.value?.confidence
  return CONFIDENCE_KEYS.includes(c) ? t(`researchCard.confidence.${c}`) : (c ?? '—')
})

const dims = computed(() =>
  (meta.value?.dimensions ?? []).map((d) => {
    const s = report.value?.scores?.[d.key] ?? { score: null, reason: '' }
    // computed scores carry their reason as code + params parts; model scores carry plain text
    const reason = s.reason_parts?.length ? s.reason_parts.map((p) => backendText(p.code, p.params)).join(' · ') : s.reason
    return { ...d, ...s, label: backendText(d.code), reason }
  }),
)
// [label, value, muted]: missing values are shown muted; `missing` is the text for a null / unknown value
const rows = (fields, data, missing = t('researchCard.unknown')) => (fields ?? []).map((f) => {
  const raw = data?.[f.key]
  if (raw == null || raw === '' || UNKNOWN_VALUES.includes(raw)) return [backendText(f.code), missing, true]
  return [backendText(f.code), raw, false]
})
const employmentGroups = computed(() =>
  (meta.value?.employment_groups ?? []).map((g) => ({ label: backendText(g.code), rows: rows(g.fields, report.value?.employment) })),
)

// ---- money cards ----
// formatSalary gives 万 (zh / ja) or K (en), the same as the offer list
const man = (n) => (n == null ? '—' : formatSalary({ salary_min: n, salary_max: n }))
const pct = (r) => `${r >= 1 ? '+' : ''}${Math.round((r - 1) * 100)}%`
const yen = (n) => t('researchCard.money.yen', { n: Math.round(n).toLocaleString('en-US') })
// the monthly total as hourly pay, and the fixed overtime's own rate as a second card when there is any
const hourlyCards = computed(() => {
  const label = t('researchCard.money.hourly')
  const h = hourlyPay(report.value)
  if (!h) return [{ label, value: t('researchCard.unknown'), tone: 'muted' }]
  const cards = [{
    label,
    value: yen(h.hourly),
    sub: h.mixed ? t('researchCard.money.hourlyMixed', { ot: h.overtimeHours }) : h.hasOvertime ? t('researchCard.money.hourlyNormal') : '',
    // the tooltip shows how the hours were worked out
    title: [
      t('researchCard.money.hoursFormula', { days: h.holidays, perDay: Number(h.perDay.toFixed(2)), hours: Math.round(h.monthHours) }),
      h.holidaysAssumed ? t('researchCard.money.holidaysAssumed', { days: h.holidays }) : '',
      h.perDayAssumed ? t('researchCard.money.perDayAssumed', { perDay: h.perDay }) : '',
    ].filter(Boolean).join('\n'),
    tone: '',
  }]
  if (h.hasOvertime) {
    const known = h.overtimeHourly != null
    cards.push({
      label: t('researchCard.money.overtimeHourly'),
      value: known ? yen(h.overtimeHourly) : t('researchCard.unknown'),
      sub: known ? '' : h.mixed ? t('researchCard.money.overtimeNoAmount', { ot: h.overtimeHours })
        : t('researchCard.money.overtimeNoHours', { amount: man(h.overtimePay) }),
      tone: known ? '' : 'muted',
    })
  }
  return cards
})
const moneyCards = computed(() => {
  const p = report.value?.pay
  const a = report.value?.salary_analysis
  if (!p) return [] // report from before the pay cards existed
  // the starting pay may not be public anywhere: the cards still show bonus / housing, salary ones read 未知
  const known = p.monthly_total != null || p.base_salary != null
  const unknown = t('researchCard.unknown')
  const monthlyRef = isReference('pay.monthly_total', 'pay.base_salary')
  const bonusRef = isReference('pay.bonus_months')
  const cards = [
    {
      label: t('researchCard.money.total'),
      ref: monthlyRef,
      tier: known ? tierTag(report.value.pay_tier) : null,
      value: known ? man(p.monthly_total) : unknown,
      sub: p.fixed_overtime_pay
        ? t('researchCard.money.overtime', {
          amount: man(p.fixed_overtime_pay),
          hours: p.fixed_overtime_hours ? t('researchCard.money.overtimeHours', { h: p.fixed_overtime_hours }) : '',
        })
        : p.fixed_overtime_hours ? t('researchCard.money.overtimeHoursOnly', { h: p.fixed_overtime_hours })
          : known ? t('researchCard.money.noOvertime') : t('researchCard.money.salaryUnknown'),
      tone: known ? '' : 'muted',
    },
    ...hourlyCards.value.map((c) => ({ ...c, ref: monthlyRef })),
    {
      label: t('researchCard.money.regular'),
      ref: monthlyRef,
      value: known ? man(a?.regular ?? p.base_salary) : unknown,
      sub: !known ? ''
        : p.allowances ? t('researchCard.money.allowanceAmount', { amount: man(p.allowances) })
          : p.allowances === 0 ? t('researchCard.money.allowanceNone') : t('researchCard.money.allowanceNotFound'),
      tone: known ? '' : 'muted',
    },
    {
      label: t('researchCard.money.bonus'),
      ref: bonusRef,
      tier: p.bonus_months != null ? tierTag(report.value.bonus_tier) : null,
      // only the months a new-grad source writes: no assumed months, no amount worked out from them
      value: p.bonus_months != null ? t('researchCard.money.bonusMonths', { n: p.bonus_months }) : unknown,
      sub: p.bonus_times ? t('researchCard.money.bonusTimesOnly', { n: p.bonus_times }, Number(p.bonus_times)) : '',
      tone: p.bonus_months == null ? 'muted' : '',
    },
    {
      label: t('researchCard.money.annual'),
      ref: a?.estimated_annual != null && (monthlyRef || bonusRef),
      value: a?.estimated_annual != null ? man(a.estimated_annual) : unknown,
      tone: a?.estimated_annual != null ? '' : 'muted',
    },
    {
      label: t('researchCard.money.housing'),
      ref: isReference('housing.allowance_amount', 'housing.company_housing_rent'),
      value: p.housing_allowance
        ? t('researchCard.money.housingMonthly', { amount: man(p.housing_allowance) })
        : p.company_housing_rent != null ? t('researchCard.money.companyHousing') : t('researchCard.money.notFound'),
      sub: [
        p.housing_allowance ? t('researchCard.money.allowance') : '',
        p.company_housing_rent != null ? t('researchCard.money.rent', { amount: man(p.company_housing_rent) }) : '',
      ].filter(Boolean).join(' · '),
      tone: p.housing_allowance || p.company_housing_rent != null ? '' : 'muted',
    },
  ]
  if (a) {
    cards.push({
      label: t('researchCard.money.package'),
      ref: monthlyRef || bonusRef,
      value: `${Math.round(a.package_ratio * 100)}%`,
      tone: '',
    })
  }
  return cards
})
const basics = computed(() => rows(meta.value?.basic_fields, report.value?.basics))

// ---- numbers checked against their sources (verify_numbers in research.py) ----
const YEN_FIELDS = ['pay.monthly_total', 'pay.base_salary', 'pay.fixed_overtime_pay', 'pay.allowances', 'allowance_items.amount',
  'housing.allowance_amount', 'housing.company_housing_rent']
const check = computed(() => {
  const v = report.value?.verification
  if (!v) return null // a report from before the check
  const items = (report.value.unverified ?? []).map((u) => t('researchCard.check.item', {
    label: backendText(u.code, u.params),
    value: YEN_FIELDS.includes(u.field) ? man(u.value) : u.value,
    reason: backendText(u.reason),
  }))
  const reviewOnly = (report.value.review_only ?? []).map((u) => t('researchCard.check.reviewItem', {
    label: backendText(u.code, u.params),
    value: YEN_FIELDS.includes(u.field) ? man(u.value) : u.value,
  }))
  return { ...v, items, reviewOnly }
})
// the pay of this offer's own posting next to the one found on the web (not scored)
const postingPay = computed(() => {
  const r = report.value
  if (!r?.posting_salary) return ''
  const head = t('researchCard.check.postingSalary', { amount: man(r.posting_salary) })
  if (r.posting_salary_gap == null) return head + t('researchCard.check.postingOnly')
  if (Math.abs(r.posting_salary_gap) < 0.03) return head + t('researchCard.check.postingSame')
  return head + t('researchCard.check.postingGap', { web: man(r.pay?.monthly_total), diff: pct(1 + r.posting_salary_gap) })
})
const lists = computed(() => [
  [t('researchCard.section.positives'), report.value?.positives],
  [t('researchCard.section.risks'), report.value?.risks],
  [t('researchCard.section.questionsToAsk'), report.value?.questions_to_ask],
  [t('researchCard.section.verifyAt'), report.value?.verify_at],
].filter(([, items]) => items?.length))
// what the company does, in plain words; a report written before `intro` existed shows the first sentence of its 主营业务
const intro = computed(() => {
  const r = report.value
  return r?.intro?.trim() || r?.business?.trim().match(/^[^。]*。?/)[0] || ''
})
const texts = computed(() => [
  [t('researchCard.section.mainBusiness'), report.value?.business],
  [t('researchCard.section.financials'), report.value?.financials],
  [t('researchCard.section.reputation'), report.value?.reputation],
].filter(([, text]) => text))
</script>

<template>
  <div class="card research">
    <div class="card-head">
      <h2>{{ $t('researchCard.title') }}</h2>
      <div class="head-actions">
        <button v-if="runs.length" class="btn sm ghost" @click="logRun = report?.run_id ?? runs[0].id">
          {{ $t('researchCard.log.button', { n: runs.length }) }}
        </button>
        <button class="btn sm" :disabled="running || !loaded || meta?.configured === false" @click="run">
          {{ running ? $t('researchCard.investigating') : report ? $t('researchCard.button.rerun') : $t('researchCard.button.start') }}
        </button>
        <button v-if="report" class="btn sm danger" :disabled="running || !loaded" @click="clear">{{ $t('researchCard.button.clear') }}</button>
      </div>
    </div>

    <div v-if="running" class="card-body run">
      <div class="phead">
        <span>{{ jobText }}</span>
        <span v-if="job?.batch" class="muted small">{{ $t('researchCard.queueRun') }}</span>
        <span v-else class="muted small num">
          {{ Math.round(progress * 100) }}%
          <template v-if="job?.elapsed != null"> · {{ $t('researchCard.progress.elapsed', { t: clock(job.elapsed) }) }}</template>
          <template v-if="job?.eta != null"> · {{ $t('researchCard.progress.eta', { t: clock(job.eta) }) }}</template>
        </span>
      </div>
      <div v-if="!job?.batch" class="pbar"><i :style="{ width: progress * 100 + '%' }" /></div>

      <div v-if="liveCalls.length" class="live">
        <h3>{{ $t('researchCard.chat.title') }} <span class="muted small">{{ $t('researchCard.live.calls', { done: liveDone, total: liveCalls.length }) }}</span></h3>
        <ResearchChat :calls="liveCalls" :load-prompt="loadLivePrompt" follow max-height="560px" />
      </div>
    </div>

    <div v-if="meta?.configured === false && meta.provider !== 'deepseek'" class="card-body muted">
      {{ $t('researchCard.noLogin.before', { provider: meta.provider_name }) }}<RouterLink to="/settings" class="link">{{ $t('researchCard.noKey.link') }}</RouterLink>{{ $t('researchCard.noLogin.after') }}
    </div>
    <div v-else-if="meta?.configured === false" class="card-body muted">
      {{ $t('researchCard.noKey.before') }}<RouterLink to="/settings" class="link">{{ $t('researchCard.noKey.link') }}</RouterLink>{{ $t('researchCard.noKey.middle') }}<code>DEEPSEEK_API_KEY</code>{{ $t('researchCard.noKey.after') }}
    </div>
    <div v-else-if="!report && !running" class="card-body muted">{{ $t('researchCard.empty', { provider: meta?.provider_name ?? 'AI' }) }}</div>

    <!-- an existing report stays readable while the AI is not set up (only re-running needs it) -->
    <template v-if="report">
      <div v-if="intro" class="card-body intro">
        <h3>{{ $t('researchCard.section.intro') }}</h3>
        <p><CiteText :text="intro" :sources="sources" /></p>
      </div>
      <div class="card-body score-row">
        <div class="total" :style="{ '--c': scoreColor(report.total) }"
          :title="report.relative != null ? $t('researchCard.relativeTitle', { company: report.benchmark.company, bench: report.benchmark.total, total: report.total }) : undefined">
          <span class="num big">{{ report.relative ?? report.total ?? '—' }}</span>
          <span class="grade">{{ report.grade ?? '' }}<template v-if="report.relative != null"> · {{ report.total }}</template></span>
        </div>
        <div class="summary">
          <div class="oname">
            {{ report.official_name || offer.company }}
            <span v-if="dispatch" class="dispatch" :class="DISPATCH_TONE[dispatch.is_dispatch]">
              {{ dispatch.is_dispatch === true ? $t('researchCard.dispatch.yes') : dispatch.is_dispatch === false ? $t('researchCard.dispatch.no') : $t('researchCard.dispatch.unknown') }}
              · {{ dispatchType }}
            </span>
            <a v-if="report.official_site" :href="report.official_site" target="_blank" rel="noopener" class="osite">{{ $t('researchCard.officialSite') }}</a>
          </div>
          <!-- no salary score -> no total (score_report in research.py) -->
          <div v-if="report.total == null" class="no-total">{{ $t('researchCard.noTotal') }}</div>
          <div v-else-if="REFERENCE_TIERS.includes(report.pay_tier)" class="no-total">{{ $t('researchCard.referenceTotal', { source: paySource }) }}</div>
          <p><CiteText :text="report.summary" :sources="sources" /></p>
          <p v-if="dispatch?.evidence || dispatch?.license" class="devidence">
            <span class="muted">{{ $t('researchCard.dispatch.evidence') }}</span>
            <CiteText :text="dispatch.evidence" :sources="sources" />
            <template v-if="dispatch.license"> · {{ $t('researchCard.dispatch.license', { no: dispatch.license }) }}</template>
          </p>
          <div class="muted small">
            {{ $t('researchCard.meta.confidence', { v: confidence }) }} ·
            <template v-if="report.data_coverage != null">{{ $t('researchCard.meta.coverage', { data: Math.round(report.data_coverage * 100), missing: Math.round((1 - report.coverage) * 100) }) }} ·</template>
            <template v-if="sources.length">{{ $t('researchCard.meta.sources', { used: usedSources.length, total: sources.length }) }} ·</template>
            {{ report.model }} · {{ formatDateTime(report.created_at) }}
          </div>
        </div>
      </div>

      <div v-if="moneyCards.length" class="card-body">
        <div class="money">
          <div v-for="c in moneyCards" :key="c.label" class="mcard" :class="c.tone" :title="c.title">
            <div class="mlabel">{{ c.label }}<span v-if="c.ref" class="basis ref" :title="referenceNote">{{ $t('researchCard.reference.tag') }}</span><span v-if="c.tier" class="basis" :class="tierClass(c.tier)" :title="paySource">{{ $t(`researchCard.tier.${c.tier}`) }}</span></div>
            <div class="mvalue num">{{ c.value }}</div>
            <div v-if="c.sub" class="msub">{{ c.sub }}</div>
          </div>
        </div>
        <div class="muted small msrc">
          {{ $t('researchCard.payData', { source: paySource }) }}
          <template v-if="report.salary_analysis"> · {{ $t('researchCard.benchmark', { source: report.salary_analysis.benchmark_source }) }}</template>
        </div>
        <div v-if="referenceNote" class="small posting">{{ referenceNote }}</div>
        <div v-if="postingPay" class="small posting" :class="{ warn: report.posting_salary_gap != null && Math.abs(report.posting_salary_gap) >= 0.1 }">{{ postingPay }}</div>
        <div v-if="check" class="check small" :class="{ warn: check.unverified }">
          <b>{{ $t('researchCard.check.title') }}</b>
          <template v-if="!check.unverified">{{ $t('researchCard.check.allOk', { n: check.checked }, check.checked) }}</template>
          <template v-else>
            {{ $t('researchCard.check.some', { bad: check.unverified, n: check.checked }) }}
            <ul><li v-for="(x, i) in check.items" :key="i">{{ x }}</li></ul>
          </template>
          <div v-if="check.reviewOnly.length" class="review-only">
            {{ $t('researchCard.check.reviewOnly') }}
            <ul><li v-for="(x, i) in check.reviewOnly" :key="i">{{ x }}</li></ul>
          </div>
        </div>
      </div>
      <div v-else class="card-body muted small">{{ $t('researchCard.legacy') }}</div>

      <div class="card-body dims">
        <div v-for="d in dims" :key="d.key" class="dim" :title="d.reason">
          <div class="dhead">
            <span>
              {{ d.label }} <span class="muted small">×{{ d.weight }}%</span>
              <span v-if="d.basis" class="basis" :class="d.basis" :title="d.basis === 'data' ? $t('researchCard.basis.data') : $t('researchCard.basis.model', { provider: reportAi })">{{ d.basis === 'data' ? $t('researchCard.basis.dataTag') : $t('researchCard.basis.modelTag') }}</span>
              <span v-if="tierTag(d.tier)" class="basis" :class="tierClass(d.tier)" :title="paySource">{{ $t(`researchCard.tier.${d.tier}`) }}</span>
              <span v-if="d.reference" class="basis ref" :title="referenceNote">{{ $t('researchCard.reference.tag') }}</span>
            </span>
            <span class="num">{{ d.score ?? '—' }}<span class="muted">/10</span></span>
          </div>
          <div class="bar"><i :style="{ width: (d.score ?? 0) * 10 + '%', background: scoreColor(d.score == null ? null : d.score * 10) }" /></div>
          <div v-if="d.reason" class="reason muted"><CiteText :text="d.reason" :sources="sources" /></div>
        </div>
      </div>

      <div v-if="report.pay" class="card-body group">
        <h3>{{ $t('researchCard.section.allowances') }} <span class="muted small">{{ $t('researchCard.section.housingHint') }}</span></h3>
        <dl v-if="report.allowance_items?.length" class="kv">
          <div v-for="(a, i) in report.allowance_items" :key="i">
            <dt>
              {{ a.name }}
              <span v-if="a.fixed != null" class="basis" :class="a.fixed ? 'data' : 'model'">{{ a.fixed ? $t('researchCard.allowance.fixed') : $t('researchCard.allowance.conditional') }}</span>
            </dt>
            <dd>
              <b v-if="a.amount" class="num">{{ $t('researchCard.money.housingMonthly', { amount: man(a.amount) }) }}</b>
              <CiteText :text="a.condition" :sources="sources" />
            </dd>
          </div>
        </dl>
        <div v-else class="muted small">{{ $t('researchCard.housingMissing') }}</div>
      </div>

      <div v-if="report.housing" class="card-body group">
        <h3>{{ $t('researchCard.section.housing') }} <span class="muted small">{{ $t('researchCard.section.housingHint') }}</span></h3>
        <dl class="kv">
          <div v-for="[k, v, unknown] in housingRows" :key="k">
            <dt>{{ k }}</dt>
            <dd :class="{ muted: unknown }"><CiteText :text="v" :sources="sources" /></dd>
          </div>
        </dl>
      </div>

      <div v-for="g in employmentGroups" :key="g.label" class="card-body group">
        <h3>{{ g.label }}</h3>
        <dl class="kv">
          <div v-for="[k, v, unknown] in g.rows" :key="k"><dt>{{ k }}</dt><dd :class="{ muted: unknown }"><CiteText :text="v" :sources="sources" /></dd></div>
        </dl>
      </div>

      <div class="card-body">
        <h3>{{ $t('researchCard.section.basics') }}</h3>
        <dl class="kv">
          <div v-for="[k, v, unknown] in basics" :key="k"><dt>{{ k }}</dt><dd :class="{ muted: unknown }"><CiteText :text="v" :sources="sources" /></dd></div>
        </dl>
      </div>

      <div class="card-body blocks">
        <section v-for="[k, text] in texts" :key="k">
          <h3>{{ k }}</h3>
          <p class="text"><CiteText :text="text" :sources="sources" /></p>
        </section>
        <section v-for="[k, items] in lists" :key="k">
          <h3>{{ k }}</h3>
          <ul><li v-for="(it, i) in items" :key="i"><CiteText :text="it" :sources="sources" /></li></ul>
        </section>
      </div>

      <div v-if="report.run_id" class="card-body">
        <details class="thinking" @toggle="loadRunCalls">
          <summary><h3>{{ $t('researchCard.section.thinking') }} <span class="muted small">{{ $t('researchCard.section.thinkingHint', { provider: reportAi }) }}</span></h3></summary>
          <div v-if="runCalls" class="run-chat">
            <ResearchChat :calls="runCalls" />
            <button class="btn sm ghost" @click="logRun = report.run_id">{{ $t('researchCard.section.thinkingFull') }}</button>
          </div>
          <div v-else class="muted small">{{ $t('researchCard.log.loading') }}</div>
        </details>
      </div>

      <div v-if="sources.length" class="card-body">
        <h3>{{ $t('researchCard.section.sources') }} <span class="muted small">{{ $t('researchCard.section.sourcesHint') }}</span></h3>
        <p v-if="report.official_error" class="small official-error">{{ $t('researchCard.source.officialError', { site: report.official_error.site, reason: backendText(report.official_error.code, report.official_error.params) }) }}</p>
        <ol class="sources">
          <li v-for="s in sources" :key="s.n" :class="{ unused: !s.used }">
            <span class="sn num" :class="{ official: s.official }">{{ s.n }}</span>
            <a :href="s.url" target="_blank" rel="noopener">{{ s.title || s.url }}</a>
            <span class="muted small">{{ s.official ? $t('researchCard.source.official') : backendText(s.page_type) }}<template v-if="s.relation === 'legal'"> · {{ $t('researchCard.source.sameLegal') }}</template><template v-if="s.error"> · {{ backendText(s.error.code, s.error.params) }}</template><template v-if="s.ai_text"> · {{ $t('researchCard.source.aiText') }}</template><template v-if="s.used"> · {{ $t('researchCard.source.facts', { n: s.facts }, s.facts) }}</template></span>
          </li>
        </ol>
      </div>

      <p class="card-body disclaimer muted">
        <template v-if="sources.length">{{ $t('researchCard.disclaimer.sources', { provider: reportAi }) }}</template>
        <template v-else>{{ $t('researchCard.disclaimer.legacy', { provider: reportAi }) }}</template>
      </p>
    </template>
    <ResearchLog v-if="logRun != null" :runs="runs" :run-id="logRun" @close="logRun = null" />
  </div>
</template>

<style scoped>
.link { color: var(--accent); }
.posting { margin-top: 6px; color: var(--text-2); }
.posting.warn, .check.warn { color: var(--warn); }
.check { margin-top: 8px; color: var(--text-2); line-height: 1.6; }
.check b { margin-right: 6px; }
.check ul { margin: 4px 0 0; padding-left: 18px; }
.check .review-only { margin-top: 4px; color: var(--text-2); }
.link:hover { text-decoration: underline; }
.research code { font-family: var(--mono); font-size: 12px; color: var(--text-2); }
.small { font-size: 12px; }
.head-actions { display: flex; gap: 8px; }

.run { border-bottom: 1px solid var(--border); }
.phead { display: flex; justify-content: space-between; gap: 12px; font-size: 13px; flex-wrap: wrap; }
.pbar { height: 8px; border-radius: 4px; background: var(--surface-3); margin: 8px 0 4px; overflow: hidden; }
.pbar i { display: block; height: 100%; border-radius: 4px; background: var(--accent); transition: width 1.2s linear; }
.live { margin-top: 14px; }
.thinking summary { cursor: pointer; list-style: none; }
.thinking summary h3 { display: inline; }
.thinking summary::before { content: '▸ '; color: var(--muted); }
.thinking[open] summary::before { content: '▾ '; }
.run-chat { margin-top: 10px; display: flex; flex-direction: column; gap: 10px; align-items: flex-start; }
.run-chat > :first-child { align-self: stretch; }
h3 { margin: 14px 0 8px; font-size: 13px; color: var(--text-2); font-weight: 600; }
h3:first-child { margin-top: 0; }

.intro { border-bottom: 1px solid var(--border); }
.intro h3 { margin-bottom: 4px; }
.intro p { margin: 0; font-size: 15px; line-height: 1.7; }
.score-row { display: flex; gap: 16px; align-items: flex-start; }
.total {
  flex: none; width: 76px; height: 76px; border-radius: 12px; display: flex; flex-direction: column;
  align-items: center; justify-content: center;
  background: color-mix(in srgb, var(--c) 14%, transparent); box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--c) 40%, transparent);
  color: color-mix(in srgb, var(--c) 75%, white);
}
.big { font-size: 28px; font-weight: 600; line-height: 1; }
.grade { font-size: 12px; font-weight: 600; margin-top: 4px; }
.no-total { font-size: 12px; color: var(--warn); margin-top: 4px; }
.oname { font-weight: 500; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.dispatch { font-size: 12px; font-weight: 600; padding: 1px 8px; border-radius: 999px; }
.dispatch.bad { background: var(--danger-soft); color: var(--danger); box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--danger) 45%, transparent); }
.dispatch.good { background: color-mix(in srgb, var(--ok) 14%, transparent); color: var(--ok); }
.dispatch.unknown { background: var(--surface-3); color: var(--muted); }
.osite { font-size: 12px; color: var(--accent); font-weight: 400; }
.osite:hover { text-decoration: underline; }
.devidence { font-size: 12px; margin: 0 0 6px !important; }
.sources { margin: 0; padding: 0; list-style: none; display: grid; grid-template-columns: repeat(auto-fill, minmax(420px, 1fr)); gap: 6px 24px; }
.sources li { display: flex; align-items: baseline; gap: 8px; font-size: 13px; min-width: 0; }
.sources li a { color: var(--text-2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; min-width: 0; }
.sources li a:hover { color: var(--accent); }
.sources li.unused a { color: var(--muted); }
.sn { flex: none; min-width: 20px; height: 18px; padding: 0 4px; border-radius: 4px; text-align: center; font-size: 11px; line-height: 18px; background: var(--accent-soft); color: var(--accent); }
.sn.official { background: color-mix(in srgb, var(--ok) 16%, transparent); color: var(--ok); }
.unused .sn { background: var(--surface-3); color: var(--muted); }
.summary p { margin: 4px 0 6px; line-height: 1.7; color: var(--text-2); }

.money { display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 10px; }
.mcard { padding: 12px 14px; border-radius: 8px; background: var(--surface-2); border: 1px solid var(--border); }
.mlabel { font-size: 12px; color: var(--muted); }
.mvalue { font-size: 22px; font-weight: 600; margin: 4px 0 2px; }
.msub { font-size: 12px; color: var(--text-2); line-height: 1.5; }
.mcard.muted .mvalue, .mcard.muted .msub { color: var(--muted); }
.msrc { margin-top: 8px; }
.group + .group { padding-top: 0; }
.dims { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 14px 24px; padding-top: 0; }
.dhead { display: flex; justify-content: space-between; font-size: 13px; }
.basis { font-size: 10px; padding: 0 5px; border-radius: 3px; margin-left: 4px; vertical-align: 1px; }
.basis.data { background: color-mix(in srgb, var(--ok) 16%, transparent); color: var(--ok); }
.basis.model { background: var(--surface-3); color: var(--muted); }
.basis.ref { background: color-mix(in srgb, var(--warn) 16%, transparent); color: var(--warn); }
.official-error { margin: 0 0 8px; color: var(--warn); }
.bar { height: 6px; border-radius: 3px; background: var(--surface-3); margin: 6px 0 4px; overflow: hidden; }
.bar i { display: block; height: 100%; border-radius: 3px; }
.reason { font-size: 12px; line-height: 1.5; }

.kv { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 10px 24px; margin: 0; }
.kv dt { font-size: 12px; color: var(--muted); }
.kv dd { margin: 2px 0 0; font-size: 13px; line-height: 1.5; word-break: break-word; }
.kv dd b { margin-right: 6px; }

.blocks { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 18px 24px; border-top: 1px solid var(--border); }
.blocks h3 { margin-top: 0; }
.text { margin: 0; line-height: 1.7; color: var(--text-2); white-space: pre-wrap; }
ul { margin: 0; padding-left: 18px; color: var(--text-2); line-height: 1.7; }
.disclaimer { margin: 0; font-size: 12px; border-top: 1px solid var(--border); }

@media (max-width: 560px) {
  .dims, .kv, .blocks, .sources { grid-template-columns: 1fr; }
}
</style>
