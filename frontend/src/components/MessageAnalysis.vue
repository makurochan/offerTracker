<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useRouter } from 'vue-router'
import ReplyButton from './ReplyButton.vue'
import ReplyDialog from './ReplyDialog.vue'
import AnalysisScheduleDialog from './AnalysisScheduleDialog.vue'
import { api } from '../api'
import { analyses, analyzeOffer, analyzing, applyMypage, confirmAction, confirmWaiting, countdown, handleBy, shortWhen, withDueTime, scheduleAction, globalJob, loadAnalysis, loadGlobalJob, myAddresses, restoreResolved } from '../analysis'
import { confirmDialog } from '../confirm'
import { outbox, refreshOutbox } from '../outbox'
import { formatDateTime } from '../constants'
import { toast } from '../toast'

// The AI 分析 of a company, shown in both the 消息 tab and the 邮件 tab (it is one analysis): AI reads the messages and the
// mails together and lists what is still to do, most urgent first, and what only waits for the company. An item points back to the
// message or mail it comes from (the other tab is opened for one that is not here) and, when it is a reply, carries the AI 回复 button.
// The analysis is saved and grows: a run hands the AI only the messages and mails it has not read yet (从头分析 hands it all again).
// A to-do is closed by its 加入日程 (it goes into the company's 日程 and is 已确认 with it: the 日程 reminds of it from now on)
// or its 忽略 (nothing to do); either folds its card, which can be opened again and taken back (撤销 / 恢复). The to-dos
// confirmed before carry 撤销 too. The 日程 the AI found are not listed here. A to-do a later run found settled is not
// deleted: it waits folded under the list with the reason, and 恢复 takes it back when the AI was wrong
const props = defineProps({
  offer: { type: Object, required: true },
  tab: { type: String, required: true }, // the tab it is shown in: 'analysis' (its own page of the company) | 'messages' | 'mail'
})
const emit = defineEmits(['goto', 'update:offer'])
const { t } = useI18n()
const router = useRouter()

const TAB_OF = { message: 'messages', mail: 'mail' }
const messages = computed(() => props.offer.messages ?? [])
const mails = computed(() => props.offer.emails ?? [])
const mine = ref([]) // my own mail address: a mail from it is my reply

const result = computed(() => analyses[props.offer.id])
const own = computed(() => !!analyzing[props.offer.id]) // a run of this page is going
// the global 分析 is working on this company
const byAll = computed(() => globalJob.value?.state === 'running' && globalJob.value.running.some((o) => o.id === props.offer.id))
const busy = computed(() => own.value || byAll.value)
// to confirm: the to-dos not confirmed yet
const pending = computed(() => result.value?.actions.filter((a) => !a.confirmed_at).length ?? 0)
const open = reactive({}) // confirmed cards that were opened again to read (action id -> true)
const confirming = reactive({}) // action ids whose confirmation is being saved
const deciding = reactive({}) // ids of the to-dos whose 加入日程 is being saved
// messages and mails the AI has not read yet (an analysis lists the ids it has read; a sync or a fetch brings in new ones)
const newer = computed(() => {
  const read = result.value?.analyzed
  const seen = { message: new Set(read?.message), mail: new Set(read?.mail) }
  return messages.value.filter((m) => !seen.message.has(m.id)).length + mails.value.filter((m) => !seen.mail.has(m.id)).length
})
const basis = computed(() =>
  [
    result.value.analyzed?.message?.length && t('analyze.nMessages', { n: result.value.analyzed.message.length }, result.value.analyzed.message.length),
    result.value.analyzed?.mail?.length && t('analyze.nMails', { n: result.value.analyzed.mail.length }, result.value.analyzed.mail.length),
  ].filter(Boolean).join(' + '),
)

const itemOf = (a) => (a.source === 'mail' ? mails.value : a.source === 'message' ? messages.value : []).find((m) => m.id === a.ref_id)
// 来源 of a to-do, shown on its card: { kind (邮件 / 消息 / 视频 …), when, label (the subject, the message's first words, the
// file name), title (the whole of it, on hover) }; gone = what it came from is not here any more (deleted, or moved to
// another company); null for one without a source (saved before to-dos kept theirs)
const MEDIA_KINDS = { video: 'video', audio: 'audio', image: 'image' }
const oneLine = (s, n) => {
  const text = (s ?? '').replace(/\s+/g, ' ').trim()
  return text.length > n ? `${text.slice(0, n)}…` : text
}
function sourceOf(a) {
  if (!a.source) return null
  if (a.source === 'media') {
    const f = (props.offer.images ?? []).find((i) => i.id === a.ref_id)
    const kind = `media.${f ? MEDIA_KINDS[f.mime.split('/')[0]] ?? 'file' : 'file'}`
    return f ? { kind, when: '', label: f.name, title: f.name } : { kind, gone: true }
  }
  const m = itemOf(a)
  if (!m) return { kind: a.source, gone: true }
  const when = m.sent_at ? shortWhen(m.sent_at) : ''
  if (a.source === 'mail') {
    const label = m.subject || t('analyze.source.noSubject')
    return { kind: 'mail', when, label, title: [m.sender_name || m.sender_addr, label].filter(Boolean).join(' · ') }
  }
  return { kind: 'message', when, label: oneLine(m.body, 40), title: [m.sender, m.category, oneLine(m.body, 200)].filter(Boolean).join(' · ') }
}
// a reply is written to what the company sent, not to the user's own message / mail
const canReply = (a) => {
  const m = itemOf(a)
  return a.kind === 'reply' && !!m && !(a.source === 'mail' ? mine.value.includes(m.sender_addr) : m.direction === 'out')
}
// worked out when shown: a deadline that was ahead when the analysis was made may be behind by now
// a to-do that is done by writing to the company (主动联系, or one a video asked for) gets an AI mail of its own
const canMail = (a) => !canReply(a) && (a.kind === 'contact' || (a.source === 'media' && a.kind === 'reply'))
const mailing = ref(null) // the to-do the AI mail dialog is open for
// a draft saved for a to-do (its 关联待办), or for the mail / message a reply to-do answers: opened again, not written anew
const draftOf = (a) =>
  (outbox[props.offer.id] ?? []).find((i) => i.status === 'draft' && i.draft?.action_id === a.id) ??
  (canReply(a) ? (outbox[props.offer.id] ?? []).find((i) => i.status === 'draft' && i.kind === a.source && i.ref_id === a.ref_id) : undefined)
const editing = ref(null) // the saved draft opened to go on writing
function closeDraft() {
  editing.value = null
  refreshOutbox(props.offer.id)
}
function closeMail() {
  mailing.value = null
  refreshOutbox(props.offer.id) // a draft saved in the dialog shows on its to-do
}
const isOpen = (a) => !a.confirmed_at || !!open[a.id]
// the open to-dos, most pressing first; the confirmed ones wait folded at the bottom, shown on demand, the ignored ones
// (closed like a confirmed one, ignored_at set too) under them
const openActions = computed(() =>
  (result.value?.actions ?? []).filter((a) => !a.confirmed_at).sort((a, b) => (handleBy(a) ?? Infinity) - (handleBy(b) ?? Infinity)),
)
const doneActions = computed(() => (result.value?.actions ?? []).filter((a) => a.confirmed_at && !a.ignored_at))
const ignoredActions = computed(() => (result.value?.actions ?? []).filter((a) => a.ignored_at))
const listed = computed(() => [...openActions.value, ...doneActions.value, ...ignoredActions.value])
// the to-dos the AI resolved (the ones the user had marked done need no second look)
const resolved = computed(() => (result.value?.resolved ?? []).filter((r) => r.type === 'action' && !r.item.confirmed_at))
const showResolved = ref(false)
const restoring = reactive({})
async function restore(r) {
  restoring[r.id] = true
  await restoreResolved(props.offer.id, r.id)
  delete restoring[r.id]
}
// 等对方: the open lines first, the done ones after them, quieter, the ignored ones last
const waitingConfirmed = (w) => result.value?.waiting_confirmed?.[w]
const waitingIgnored = (w) => result.value?.waiting_ignored?.[w]
const waitingList = computed(() => {
  const all = result.value?.waiting ?? []
  return [...all.filter((w) => !waitingConfirmed(w)), ...all.filter((w) => waitingConfirmed(w) && !waitingIgnored(w)), ...all.filter(waitingIgnored)]
})
const openWaiting = computed(() => waitingList.value.filter((w) => !waitingConfirmed(w)).length)
const confirmingWaiting = reactive({})
async function setWaiting(w, op) {
  confirmingWaiting[w] = true
  await confirmWaiting(props.offer.id, w, op)
  delete confirmingWaiting[w]
}
// the edge and the deadline chip follow the countdown (an open one), or plain grey (a confirmed one)
const level = (a) => (a.confirmed_at ? '' : countdown(a)?.level ?? '')

// a to-do of this tab's kind is scrolled to; one of the other tab opens that tab and scrolls there; one of a video (or
// another file) opens the 图片 / 视频 tab
function view(a) {
  if (a.source === 'media') router.push(`/offers/${props.offer.id}/images`)
  else if (TAB_OF[a.source] === props.tab) emit('goto', a.ref_id)
  else router.push({ path: `/offers/${props.offer.id}/${TAB_OF[a.source]}`, query: { focus: a.ref_id } })
}

// op 'confirm' | 'ignore' | 'undo'
async function setConfirmed(a, op) {
  confirming[a.id] = true
  if (await confirmAction(props.offer.id, a.id, op)) delete open[a.id] // confirmed or ignored: folded; taken back: open anyway
  delete confirming[a.id]
}

// 加入日程 (any to-do; one without a date comes on the day advised or today, to be set) first shows what the AI made of
// it, to check and correct:
// { id, draft, add(body) } while the dialog is open
const checking = ref(null)

function toCalendar(a) {
  checking.value = { id: a.id, draft: withDueTime(a.draft, a.due?.slice(11, 16)), add: (body) => scheduleAction(props.offer.id, a.id, body) }
}

// the dialog's 加入日程: saved as checked; false keeps the dialog open
async function addChecked(body) {
  const { id, add } = checking.value
  deciding[id] = true
  const ok = await add(body)
  if (ok) {
    checking.value = null
    await refreshSchedules()
  }
  delete deciding[id]
  return ok
}

// the company's 日程 and 进展 as they are now, so the 日程 tab counts the one just added
async function refreshSchedules() {
  const offerId = props.offer.id
  try {
    const { schedules: list, events } = await api.getOffer(offerId)
    if (props.offer.id === offerId) emit('update:offer', { ...props.offer, schedules: list, events })
  } catch (e) {
    toast(e.message, 'err')
  }
}

// the 会社マイページ login the AI read (url / account / password). It goes into the company's card only when the user confirms it
// here (填入, one field or all of them); differs = the fields the card does not hold yet (empty there, or something else)
const MYPAGE_FIELDS = ['url', 'account', 'password']
const mypage = computed(() => result.value?.mypage ?? null)
const filling = ref(false)
async function fillMypage(fields = null) {
  const m = mypage.value
  filling.value = true
  if (await applyMypage(props.offer.id, fields)) {
    // the card on 概览 shows the offer this page has
    const filled = MYPAGE_FIELDS.filter((k) => m[k] && (!fields || fields.includes(k)))
    emit('update:offer', { ...props.offer, ...Object.fromEntries(filled.map((k) => [`mypage_${k}`, m[k]])) })
    toast(t('analyze.mypage.done'))
  }
  filling.value = false
}

// 从头分析 sends everything to the AI again, so it asks first
async function runFull() {
  if (!(await confirmDialog(t('analyze.fullConfirm'), { title: t('analyze.fullTitle'), okText: t('analyze.runFull') }))) return
  analyzeOffer(props.offer.id, { full: true })
}

onMounted(async () => {
  if (!globalJob.value) loadGlobalJob() // a global run that started before this page was opened
  mine.value = await myAddresses()
})

watch(
  () => props.offer.id,
  (id) => {
    loadAnalysis(id)
    refreshOutbox(id)
  },
  { immediate: true },
)
</script>

<template>
  <section class="analysis">
    <AnalysisScheduleDialog v-if="checking" :draft="checking.draft" :add="addChecked" @close="checking = null" />
    <ReplyDialog v-if="mailing" :offer-id="offer.id" :company="offer.company" kind="mail" :action-id="mailing" @close="closeMail" />
    <ReplyDialog
      v-if="editing" :offer-id="offer.id" :company="offer.company" :kind="editing.kind" :ref-id="editing.ref_id" :saved="editing"
      @close="closeDraft"
    />
    <header>
      <h3>{{ $t('analyze.title') }}</h3>
      <span v-if="own" class="muted hint">{{ $t('analyze.busyHint') }}</span>
      <span v-else-if="byAll" class="muted hint">{{ $t('analyze.busyAll') }}</span>
      <span v-else-if="result?.actions.length" class="hint" :class="pending ? 'muted' : 'ok'">
        {{ pending ? $t('analyze.pending', { n: pending }) : $t('analyze.allConfirmed') }}
      </span>
      <span class="spacer" />
      <button v-if="result" type="button" class="btn ghost sm" :disabled="busy" :title="$t('analyze.fullTip')" @click="runFull">{{ $t('analyze.runFull') }}</button>
      <button v-if="!result" type="button" class="btn primary sm" :disabled="busy" :title="$t('analyze.tip')" @click="analyzeOffer(offer.id)">
        {{ busy ? $t('analyze.running') : $t('analyze.run') }}
      </button>
      <button v-else type="button" class="btn sm" :disabled="busy || !newer" :title="newer ? $t('analyze.tip') : $t('analyze.noNew')" @click="analyzeOffer(offer.id)">
        {{ busy ? $t('analyze.running') : $t('analyze.runNew', { n: newer }) }}
      </button>
    </header>

    <p v-if="result && newer" class="stale">{{ $t('analyze.stale', { n: newer }, newer) }}</p>

    <template v-if="result">
      <div v-if="result.summary" class="summary"><span class="spark">✦</span><p>{{ result.summary }}</p></div>

      <h4 v-if="result.actions.length" class="sec">{{ $t('analyze.todos') }}<span class="n">{{ openActions.length }}</span></h4>
      <!-- nothing open: said under the heading, above the confirmed and ignored ones -->
      <p v-if="!openActions.length && !pending" class="none">{{ $t('analyze.none') }}</p>
      <ol v-if="listed.length" class="actions">
        <template v-for="a in listed" :key="a.id">
        <li v-if="a.id === doneActions[0]?.id" class="done-head">✓ {{ $t('analyze.doneGroup', { n: doneActions.length }) }}</li>
        <li v-if="a.id === ignoredActions[0]?.id" class="done-head">{{ $t('analyze.ignoredGroup', { n: ignoredActions.length }) }}</li>
        <li :class="[a.priority, level(a), { done: a.confirmed_at }]">
          <div class="top">
            <span class="prio">{{ $t(`analyze.priority.${a.priority}`) }}</span>
            <span class="tag kind">{{ $t(`analyze.kind.${a.kind}`) }}</span>
            <strong class="title">{{ a.title }}</strong>
            <span v-if="a.quote_ok === false && !a.confirmed_at" class="dup-tag" :title="$t('analyze.noBasisTip', { quote: a.quote })">{{ $t('analyze.noBasis') }}</span>
            <span v-if="a.due || (!a.confirmed_at && countdown(a))" class="dl num" :class="[level(a), { soft: !a.confirmed_at && countdown(a)?.soft }]" :title="$t('analyze.countdown.tip')">
              <template v-if="!a.confirmed_at && countdown(a)">⏱ </template>
              <template v-if="a.due">{{ shortWhen(a.due) }}</template>
              <template v-if="a.due && !a.confirmed_at && countdown(a)"> · </template>
              <template v-if="!a.confirmed_at && countdown(a)">{{ countdown(a).text }}</template>
            </span>
            <template v-if="a.on_calendar === 'added'">
              <span class="done-tag">✓ {{ $t('analyze.scheduleAdded') }}</span>
              <RouterLink :to="`/offers/${offer.id}/schedule`" class="link">{{ $t('analyze.viewSchedule') }}</RouterLink>
            </template>
            <span v-else-if="a.on_calendar === 'exists'" class="dup-tag" :title="$t('analyze.scheduleExistsTip')">{{ $t('analyze.scheduleExists') }}</span>
            <template v-if="a.confirmed_at">
              <span v-if="a.ignored_at" class="ignored-tag" :title="formatDateTime(a.ignored_at)">{{ $t('analyze.ignored') }}</span>
              <span v-else class="done-tag" :title="formatDateTime(a.confirmed_at)">✓ {{ $t('analyze.confirmed') }}</span>
              <button type="button" class="link" @click="open[a.id] = !open[a.id]">{{ open[a.id] ? $t('analyze.fold') : $t('analyze.unfold') }}</button>
            </template>
          </div>
          <template v-if="isOpen(a)">
            <p v-if="a.detail" class="detail">{{ a.detail }}</p>
            <p v-if="sourceOf(a)" class="src">
              <span class="src-head">{{ $t('analyze.source.from') }}</span>
              <span v-if="sourceOf(a).gone" class="muted">{{ $t(`analyze.source.${sourceOf(a).kind}`) }} · {{ $t('analyze.source.gone') }}</span>
              <button v-else type="button" class="src-link" :title="sourceOf(a).title" @click="view(a)">
                <span class="src-kind">{{ $t(`analyze.source.${sourceOf(a).kind}`) }}</span>
                <span v-if="sourceOf(a).when" class="num muted">{{ sourceOf(a).when }}</span>
                <span class="src-label">{{ sourceOf(a).label }}</span>
              </button>
            </p>
            <div class="ops">
              <a v-if="a.url" :href="a.url" target="_blank" rel="noopener noreferrer" class="link">{{ $t('analyze.openLink') }}</a>
              <button v-if="draftOf(a)" type="button" class="btn primary sm" :title="formatDateTime(draftOf(a).send_at)" @click="editing = draftOf(a)">
                ✎ {{ $t('analyze.editDraft') }}
              </button>
              <ReplyButton v-else-if="canReply(a)" :offer-id="offer.id" :company="offer.company" :kind="a.source" :ref-id="a.ref_id" />
              <button v-else-if="canMail(a)" type="button" class="btn primary sm" @click="mailing = a.id">✦ {{ $t('analyze.writeMail') }}</button>
              <span class="spacer" />
              <button
                v-if="a.draft && !a.ignored_at" type="button" class="btn sm" :disabled="deciding[a.id]" :title="$t('analyze.addScheduleTip')"
                @click="toCalendar(a)"
              >📅 {{ $t('analyze.addSchedule') }}</button>
              <button v-if="a.ignored_at" type="button" class="link" :disabled="confirming[a.id]" @click="setConfirmed(a, 'undo')">{{ $t('analyze.restore') }}</button>
              <button v-else-if="a.confirmed_at" type="button" class="link" :disabled="confirming[a.id]" @click="setConfirmed(a, 'undo')">{{ $t('analyze.unconfirm') }}</button>
              <button v-else type="button" class="btn sm" :disabled="confirming[a.id]" :title="$t('analyze.ignoreTip')" @click="setConfirmed(a, 'ignore')">
                {{ $t('analyze.ignore') }}
              </button>
            </div>
          </template>
        </li>
        </template>
      </ol>

      <div v-if="resolved.length" class="resolved">
        <button type="button" class="link" :aria-expanded="showResolved" :title="$t('analyze.resolvedTip')" @click="showResolved = !showResolved">
          {{ showResolved ? '▾' : '▸' }} {{ $t('analyze.resolved', { n: resolved.length }) }}
        </button>
        <ul v-if="showResolved">
          <li v-for="r in resolved" :key="r.id">
            <div class="rtext">
              <span class="rtitle">{{ r.item.title }}</span>
              <span class="muted">{{ [r.reason, formatDateTime(r.resolved_at)].filter(Boolean).join(' · ') }}</span>
            </div>
            <button v-if="itemOf(r)" type="button" class="link" @click="view(r)">{{ $t(r.source === 'mail' ? 'analyze.viewMail' : 'analyze.viewMessage') }}</button>
            <button type="button" class="btn sm" :disabled="busy || restoring[r.id]" :title="$t('analyze.restoreTip')" @click="restore(r)">{{ $t('analyze.restore') }}</button>
          </li>
        </ul>
      </div>

      <div v-if="result.waiting.length" class="waiting">
        <h4 class="sec">{{ $t('analyze.waiting') }}<span class="n">{{ openWaiting }}</span></h4>
        <ul>
          <li v-for="w in waitingList" :key="w" :class="{ done: waitingConfirmed(w), ignored: waitingIgnored(w) }">
            <span class="wtext">{{ w }}</span>
            <template v-if="waitingIgnored(w)">
              <span class="ignored-tag" :title="formatDateTime(waitingIgnored(w))">{{ $t('analyze.ignored') }}</span>
              <button type="button" class="link" :disabled="confirmingWaiting[w]" @click="setWaiting(w, 'undo')">{{ $t('analyze.restore') }}</button>
            </template>
            <template v-else-if="waitingConfirmed(w)">
              <span class="done-tag" :title="formatDateTime(waitingConfirmed(w))">✓ {{ $t('analyze.confirmed') }}</span>
              <button type="button" class="link" :disabled="confirmingWaiting[w]" @click="setWaiting(w, 'undo')">{{ $t('analyze.unconfirm') }}</button>
            </template>
            <template v-else>
              <button type="button" class="btn sm" :disabled="confirmingWaiting[w]" @click="setWaiting(w, 'confirm')">{{ $t('analyze.confirm') }}</button>
              <button type="button" class="btn sm" :disabled="confirmingWaiting[w]" :title="$t('analyze.ignoreWaitingTip')" @click="setWaiting(w, 'ignore')">
                {{ $t('analyze.ignore') }}
              </button>
            </template>
          </li>
        </ul>
      </div>

      <div v-if="mypage" class="mypage">
        <h4 class="sec">{{ $t('analyze.mypage.title') }}</h4>
        <dl>
          <div v-for="k in MYPAGE_FIELDS.filter((k) => mypage[k])" :key="k" :class="{ differs: mypage.differs?.includes(k) }">
            <dt>{{ $t(`offerDetail.mypage.${k}`) }}</dt>
            <dd :class="{ num: k !== 'url' }">
              <a v-if="k === 'url'" :href="mypage.url" target="_blank" rel="noopener noreferrer" class="link">{{ mypage.url }} ↗</a>
              <template v-else>{{ mypage[k] }}</template>
              <template v-if="mypage.differs?.includes(k)">
                <span v-if="offer[`mypage_${k}`]" class="dup-tag" :title="$t('analyze.mypage.differsTip', { value: offer[`mypage_${k}`] })">{{ $t('analyze.mypage.differs') }}</span>
                <button type="button" class="link" :disabled="filling" @click="fillMypage([k])">{{ $t('analyze.mypage.fillOne') }}</button>
              </template>
              <span v-else class="done-tag">✓ {{ $t('analyze.mypage.filled') }}</span>
            </dd>
          </div>
        </dl>
        <div class="ops">
          <button v-if="itemOf(mypage)" type="button" class="link" @click="view(mypage)">{{ $t(mypage.source === 'mail' ? 'analyze.viewMail' : 'analyze.viewMessage') }}</button>
          <span class="spacer" />
          <button v-if="mypage.differs?.length" type="button" class="btn primary sm" :disabled="filling" :title="$t('analyze.mypage.fillTip')" @click="fillMypage()">
            {{ $t('analyze.mypage.fill') }}
          </button>
        </div>
      </div>

      <footer>
        <span class="muted note">{{ $t('analyze.footer', { time: formatDateTime(result.created_at), basis }) }}</span>
      </footer>
    </template>
  </section>
</template>

<style scoped>
.analysis { margin: 8px 0 14px; padding: 10px 14px 12px; border: 1px solid var(--border); border-radius: var(--radius); background: var(--surface); }
header { display: flex; align-items: center; gap: 10px; min-width: 0; }
h3 { margin: 0; font-size: 13px; }
h4 { margin: 0 0 4px; font-size: 12px; font-weight: 600; color: var(--text-2); }
.hint { font-size: 12px; }
.hint.ok { color: var(--ok); }
.spacer { flex: 1; }

.stale { margin: 10px 0 0; font-size: 12px; color: var(--warn); }
/* the summary: a callout above the lists */
.summary {
  display: flex; gap: 10px; margin: 10px 0 0; padding: 10px 12px; border-radius: var(--radius-sm);
  background: color-mix(in srgb, var(--accent) 7%, transparent); box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--accent) 16%, transparent);
}
.summary p { margin: 0; font-size: 13px; line-height: 1.75; overflow-wrap: anywhere; }
.spark { flex: none; color: var(--accent); line-height: 1.75; }
/* a section title with its count */
h4.sec { display: flex; align-items: center; gap: 6px; margin: 16px 0 0; font-size: 12px; letter-spacing: .02em; }
.sec .n { min-width: 18px; padding: 0 5px; border-radius: 999px; background: var(--surface-3); color: var(--text-2); font: 600 11px/17px var(--font); text-align: center; }

/* one to-do per row, most pressing first; the edge follows the countdown */
.actions { list-style: none; margin: 8px 0 0; padding: 0; display: flex; flex-direction: column; gap: 6px; }
.actions > li {
  padding: 9px 12px; border: 1px solid var(--border); border-left: 3px solid var(--accent); border-radius: var(--radius-sm); background: var(--surface-2);
  transition: border-color .15s;
}
.actions > li:hover { border-color: var(--border-strong); }
.actions > li.soon { border-left-color: var(--warn); }
.actions > li.urgent, .actions > li.over { border-left-color: var(--danger); }
/* a confirmed one is read: folded to its title line, quieter, no urgency colour */
.actions > li.done { border-left-color: var(--muted); background: none; }
.actions > li.done .top > :not(.link):not(.done-tag):not(.ignored-tag) { opacity: .6; }
.top { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; min-width: 0; }
.prio { flex: none; padding: 0 8px; border-radius: 999px; font-size: 11px; line-height: 18px; background: var(--surface-3); color: var(--text-2); }
.high .prio { background: var(--danger-soft); color: var(--danger); }
.medium .prio { background: color-mix(in srgb, var(--warn) 16%, transparent); color: var(--warn); }
.low .prio { background: var(--accent-soft); color: var(--accent); }
.done .prio { background: var(--surface-3); color: var(--text-2); }
.kind { flex: none; font-size: 11px; padding: 0 7px; }
.title { font-size: 13px; min-width: 0; overflow-wrap: anywhere; }
/* the deadline and the time left to handle the to-do (analysis.js countdown), in one chip at the right */
.dl { margin-left: auto; flex: none; padding: 0 9px; border-radius: 999px; font-size: 11.5px; line-height: 20px; white-space: nowrap; background: var(--surface-3); color: var(--text-2); }
.dl.soon { background: color-mix(in srgb, var(--warn) 16%, transparent); color: var(--warn); }
.dl.urgent, .dl.over { background: var(--danger-soft); color: var(--danger); }
.dl.over { font-weight: 600; }
/* no deadline is known: the time is only a guide */
.dl.soft { background: none; box-shadow: inset 0 0 0 1px var(--surface-3); }
/* the confirmed ones come last, under a heading of their own */
.actions > li.done-head { padding: 8px 2px 0; border: 0; background: none; font-size: 12px; font-weight: 600; color: var(--muted); }
.done-tag { flex: none; padding: 0 8px; border-radius: 999px; font-size: 11px; line-height: 18px; background: color-mix(in srgb, var(--ok) 16%, transparent); color: var(--ok); }
/* 忽略: closed without being done */
.ignored-tag { flex: none; padding: 0 8px; border-radius: 999px; font-size: 11px; line-height: 18px; background: var(--surface-3); color: var(--muted); }
.detail { margin: 6px 0 0; font-size: 12.5px; line-height: 1.7; color: var(--text-2); overflow-wrap: anywhere; white-space: pre-wrap; }
/* 来源: the message, mail or file the to-do comes from */
.src { display: flex; align-items: center; gap: 6px; min-width: 0; margin: 6px 0 0; font-size: 12px; }
.src-head { flex: none; color: var(--muted); }
.src-link {
  display: inline-flex; align-items: center; gap: 6px; min-width: 0; max-width: 100%; padding: 1px 8px; border: 1px solid var(--border);
  border-radius: 999px; background: var(--surface-2); color: var(--text-2); font: 12px var(--font); cursor: pointer;
}
.src-link:hover { border-color: var(--accent); color: var(--text); }
.src-kind { flex: none; color: var(--accent); }
.src-label { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ops { display: flex; align-items: center; flex-wrap: wrap; gap: 6px 14px; margin-top: 6px; }
.ops .btn { flex: none; }
.link { padding: 0; border: 0; background: none; color: var(--accent); font: 12px var(--font); cursor: pointer; }
.link:hover { text-decoration: underline; }
.link:disabled { opacity: .5; cursor: default; }

.dup-tag { flex: none; padding: 0 8px; border-radius: 999px; font-size: 11px; line-height: 18px; background: color-mix(in srgb, var(--warn) 16%, transparent); color: var(--warn); }

.none { margin: 0 0 10px; font-size: 13px; color: var(--ok); }
/* what the AI resolved: folded, quieter than the to-dos */
.resolved { margin-top: 10px; }
.resolved ul { list-style: none; margin: 6px 0 0; padding: 0; display: flex; flex-direction: column; gap: 6px; font-size: 12.5px; line-height: 1.6; }
.resolved li { display: flex; align-items: center; gap: 12px; padding: 6px 12px; border: 1px dashed var(--border); border-radius: var(--radius-sm); }
.resolved li > button { flex: none; }
.rtext { flex: 1; min-width: 0; display: flex; flex-direction: column; overflow-wrap: anywhere; }
.rtitle { color: var(--text-2); text-decoration: line-through; }
/* what waits for the company: quieter than the to-dos, a hollow dot each */
.waiting ul { list-style: none; margin: 8px 0 0; padding: 0; display: flex; flex-direction: column; gap: 4px; font-size: 12.5px; line-height: 1.7; color: var(--text-2); }
.waiting li { position: relative; display: flex; align-items: center; gap: 10px; padding-left: 16px; min-height: 28px; }
.waiting li::before { content: ''; position: absolute; left: 3px; top: 50%; width: 6px; height: 6px; margin-top: -3px; border-radius: 50%; box-shadow: inset 0 0 0 1.5px var(--muted); }
.wtext { flex: 1; min-width: 0; overflow-wrap: anywhere; }
.waiting li .btn { flex: none; }
.waiting li.done .wtext { opacity: .55; }
.waiting li.done::before { background: var(--ok); box-shadow: none; }
.waiting li.ignored::before { background: var(--muted); }
/* the 会社マイページ login the AI read: label / value rows */
.mypage dl { margin: 8px 0 0; display: flex; flex-direction: column; gap: 4px; font-size: 12.5px; }
.mypage dl > div { display: flex; align-items: baseline; gap: 12px; min-width: 0; }
.mypage dt { flex: none; width: 52px; color: var(--muted); }
.mypage dd { margin: 0; min-width: 0; display: flex; align-items: center; flex-wrap: wrap; gap: 8px; overflow-wrap: anywhere; user-select: all; }
.mypage dd .dup-tag { user-select: none; }
footer { display: flex; align-items: center; gap: 12px; margin-top: 14px; padding-top: 10px; border-top: 1px solid var(--border); }
.note { flex: 1; min-width: 0; font-size: 11px; line-height: 1.6; }
</style>
