<script setup>
import { computed, nextTick, onBeforeUnmount, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { api, codeMessage } from '../api'
import { confirmDialog } from '../confirm'
import { daysUntil, formatDate, formatDateTime } from '../constants'
import { currentLocale } from '../i18n'
import { siteLabel } from '../jaLabels'
import { toast } from '../toast'
import Modal from './Modal.vue'

// 承認 / 受諾 / 辞退 of an offer that waits for an answer on its site (OfferBox, TechOffer). The answer is done by Chrome
// in the background (like a reply); the card shows it while it runs and what came of it, then reloads the offer for its new
// status. The 辞退 dialog follows the site's own form (info.decline): one reason or several, each with the details the site
// asks for, and a free text box where the site has one. Accepting asks for the site's answer and message where it has them
// (TechOffer), else it is only confirmed (OfferBox). An offer approved before can be given up where the site allows it
// (OfferBox: オファー承認の取り消し, info.cancel): a message to the company and two questions, each with one answer.
const props = defineProps({ offer: { type: Object, required: true } })
const emit = defineEmits(['update:offer'])
const { t } = useI18n()

const info = ref(null)
const submitting = ref(false)
// picks: reason value -> chosen details (a reason is chosen while it has a key)
const declineForm = reactive({ open: false, picks: {}, detail: '' })
const approveForm = reactive({ open: false, choice: '', message: '' })
const noAnswer = () => ({ value: '', details: [], text: '' })
// topic: the 辞退主题 the AI writes about ('' = none), points: what else it is asked to put in the
// message; before: the message an AI draft replaced (for 撤销), null = none
const cancelForm = reactive({ open: false, message: '', topic: '', points: '', before: null, contact: noAnswer(), reason: noAnswer() })
const DAY = 24 * 3600 * 1000

const last = computed(() => info.value?.last)
const running = computed(() => ['pending', 'sending'].includes(last.value?.status))
// a finished answer stays on the card for a day; a failed one until the next try, or until a sync shows the offer
// can no longer be answered / given up (done on the site itself)
const lastShown = computed(() => last.value && (running.value || (last.value.status === 'failed' && (last.value.kind === 'cancel' ? info.value?.cancelable : info.value?.waiting))
  || (last.value.status === 'sent' && Date.now() - new Date(last.value.sent_at).getTime() < DAY)))
const shown = computed(() => info.value?.supported && (info.value.waiting || info.value.cancelable || lastShown.value))
const canAnswer = computed(() => info.value?.waiting && !running.value)
const canCancel = computed(() => info.value?.cancelable && !running.value)
const title = computed(() => t(info.value.waiting ? 'siteAction.waitingTitle' : info.value.cancelable ? 'siteAction.approvedTitle' : 'siteAction.title', { site: info.value.site }))
const deadline = computed(() => {
  const d = props.offer.deadline
  if (!d) return ''
  const n = daysUntil(d)
  const due = n < 0 ? t('offerDetail.due.past', { n: -n }, -n) : n === 0 ? t('offerDetail.due.today') : t('offerDetail.due.left', { n }, n)
  return t('siteAction.deadline', { date: formatDate(d), due })
})
const can = (action) => info.value?.actions.includes(action)
const approveCfg = computed(() => info.value?.approve ?? { label: '', choices: [], message: false })
// the sites' own words (承認する / 受諾する, reasons, details) come from the backend in Japanese: siteLabel shows them translated
const approveLabel = computed(() => (approveCfg.value.label ? siteLabel(approveCfg.value.label) : t('siteAction.approve')))
const actionLabel = (kind) => (kind === 'approve' ? approveLabel.value : t(kind === 'cancel' ? 'siteAction.cancel' : 'siteAction.decline'))

const cfg = computed(() => info.value?.decline ?? { multi: false, text: 'always', items: [] })
const picked = computed(() => Object.entries(declineForm.picks).map(([value, details]) => ({ value, details })))
const isPicked = (r) => r.value in declineForm.picks
function toggleReason(r, on) {
  if (!cfg.value.multi) declineForm.picks = {}
  if (on) declineForm.picks[r.value] = declineForm.picks[r.value] ?? []
  else delete declineForm.picks[r.value]
}
function toggleDetail(r, d, on) {
  const list = declineForm.picks[r.value] ?? []
  declineForm.picks[r.value] = r.detail_multi ? (on ? [...list, d] : list.filter((x) => x !== d)) : [d]
}
// reasons that ask for details but have none chosen yet
const missingDetails = computed(() => cfg.value.items.filter((r) => isPicked(r) && r.details.length && !declineForm.picks[r.value].length))
const declineReady = computed(() => picked.value.length > 0 && !missingDetails.value.length)
const showText = computed(() => cfg.value.text === 'always'
  || picked.value.some((p) => cfg.value.text_values?.includes(p.value) || p.details.some((d) => cfg.value.text_values?.includes(d))))

// 承認の取り消し: the two questions of the site's form. 「自分には合わないと感じたため」 is only offered after a contact, and the
// text box only opens for 「その他（自由記述）」
const HAD_CONTACT = '1'
const questions = computed(() => ['contact', 'reason'].map((key) => ({
  key,
  title: t(key === 'contact' ? 'siteAction.cancelContact' : 'siteAction.cancelReason'),
  items: (info.value?.cancel?.[key].items ?? []).filter((i) => !i.after_contact || cancelForm.contact.value === HAD_CONTACT),
})))
const opensText = (item, a) => !!item.text && a.value === item.value && (!item.text_for || a.details.includes(item.text_for))
function pickAnswer(key, value) {
  cancelForm[key] = { ...noAnswer(), value }
  const reason = info.value.cancel.reason.items.find((i) => i.value === cancelForm.reason.value)
  if (reason?.after_contact && cancelForm.contact.value !== HAD_CONTACT) cancelForm.reason = noAnswer()
}
const cancelReady = computed(() => !!cancelForm.message.trim() && questions.value.every(({ key, items }) => {
  const a = cancelForm[key]
  const item = items.find((i) => i.value === a.value)
  return item && (!item.details.length || a.details.length) && (!opensText(item, a) || a.text.trim())
}))

function lastText() {
  const l = last.value
  const what = actionLabel(l.kind)
  if (l.status === 'pending') return t('siteAction.state.pending', { what })
  if (l.status === 'sending') return t('siteAction.state.sending', { what, site: info.value.site })
  if (l.status === 'sent') return t('siteAction.state.done', { what, time: formatDateTime(l.sent_at) })
  return t('siteAction.state.failed', { what })
}
// the reasons of the last 辞退, rebuilt from what was sent (outbox subject: JSON [{value, details}]) so they show translated;
// the backend's own Japanese summary where that cannot be read
const lastReasons = computed(() => {
  const l = last.value
  const sep = currentLocale() === 'en' ? ', ' : '、'
  const show = (label, details) => siteLabel(label) + (details?.length ? `（${details.map(siteLabel).join(sep)}）` : '')
  if (l?.kind === 'cancel') return show(l.cancel_reason.label, l.cancel_reason.details)
  if (l?.kind !== 'decline') return ''
  try {
    const picks = JSON.parse(l.subject)
    if (!Array.isArray(picks)) return l.reasons_text ?? '' // the first OfferBox release stored the bare reason value
    const labelOf = (v) => cfg.value.items.find((r) => r.value === v)?.label ?? v
    return picks.map((p) => show(labelOf(p.value), p.details)).join(sep)
  } catch {
    return l.reasons_text ?? ''
  }
})
const lastError = computed(() => (last.value?.error ? codeMessage(last.value.error.code, last.value.error.params ?? {}) : ''))

async function load() {
  try {
    const before = info.value?.last
    info.value = await api.getSiteAction(props.offer.id)
    const now = info.value.last
    // finished while the page looked: tell, and show the offer's new status
    if (before && now && before.id === now.id && ['pending', 'sending'].includes(before.status) && before.status !== now.status) {
      if (now.status === 'sent') {
        toast(t('siteAction.doneToast', { what: actionLabel(now.kind) }))
        emit('update:offer', await api.getOffer(props.offer.id))
      } else if (now.status === 'failed') {
        toast(t('siteAction.failedToast', { error: lastError.value }), 'err', 8000)
      }
    }
  } catch {
    // the card stays as it was
  }
}

let timer = null
watch(() => props.offer.id, () => { info.value = null; load() }, { immediate: true })
watch(running, (on) => {
  clearInterval(timer)
  timer = on ? setInterval(load, 3000) : null
})
onBeforeUnmount(() => clearInterval(timer))

async function start(data) {
  submitting.value = true
  try {
    await api.createSiteAction(props.offer.id, data)
    toast(t('siteAction.queued'))
    await load()
    return true
  } catch (e) {
    toast(e.message, 'err')
    return false
  } finally {
    submitting.value = false
  }
}

async function approve() {
  const c = approveCfg.value
  // a site that asks for an answer or takes a message gets the dialog; else (OfferBox) it is only confirmed
  if (c.choices.length || c.message) {
    Object.assign(approveForm, { open: true, choice: c.choices[0]?.value ?? '', message: '' })
    return
  }
  const ok = await confirmDialog(t('siteAction.approveConfirm', { company: props.offer.company, site: info.value.site }), {
    title: t('siteAction.approveTitle'), okText: approveLabel.value,
  })
  if (ok) await start({ action: 'approve' })
}

async function sendApprove() {
  const ok = await confirmDialog(t('siteAction.acceptConfirm', { company: props.offer.company, site: info.value.site, what: approveLabel.value }), {
    title: t('siteAction.acceptTitle', { what: approveLabel.value }), okText: approveLabel.value,
  })
  if (!ok) return
  if (await start({ action: 'approve', choice: approveForm.choice, detail: approveForm.message.trim() })) approveForm.open = false
}

function openDecline() {
  Object.assign(declineForm, { open: true, picks: {}, detail: '' })
}

async function decline() {
  if (!picked.value.length) return toast(t('siteAction.needReason'), 'err')
  if (missingDetails.value.length) return toast(t('siteAction.needDetails', { reason: siteLabel(missingDetails.value[0].label) }), 'err')
  const ok = await confirmDialog(t('siteAction.declineConfirm', { company: props.offer.company, site: info.value.site }), {
    title: t('siteAction.declineTitle'), okText: t('siteAction.decline'), danger: true,
  })
  if (!ok) return
  const data = { action: 'decline', reasons: picked.value, detail: showText.value ? declineForm.detail.trim() : '' }
  if (await start(data)) declineForm.open = false
}

function openCancel() {
  Object.assign(cancelForm, { open: true, message: '', topic: '', points: '', before: null, contact: noAnswer(), reason: noAnswer() })
  draftNo++ // a draft still being written for the dialog as it was before is dropped
  drafting.value = false
  newTopic.value = null
  loadTopics()
}

// 辞退主题: the built-in ones, and the user's own (settings.withdraw_topics, shared by every company and browser)
const TOPICS = ['tookOffer', 'focusOthers', 'direction', 'conditions', 'studies', 'personal']
const builtinTopics = computed(() => TOPICS.map((k) => t(`siteAction.cancelTopics.${k}`)))
const ownTopics = ref([])
const newTopic = ref(null) // the one being typed, null = the ＋ button is shown
const newTopicEl = ref(null)
async function loadTopics() {
  try {
    ownTopics.value = (await api.getSettings()).withdraw_topics ?? []
  } catch {
    // the built-in ones still work
  }
}
async function saveTopics(list) {
  try {
    ownTopics.value = (await api.saveSettings({ withdraw_topics: list })).withdraw_topics ?? []
    return true
  } catch (e) {
    toast(e.message, 'err')
    return false
  }
}
const pickTopic = (topic) => { cancelForm.topic = cancelForm.topic === topic ? '' : topic }
async function typeTopic() {
  newTopic.value = ''
  await nextTick()
  newTopicEl.value?.focus()
}
// Enter keeps it; leaving the box does too, so a typed topic is not lost. The box is closed first: closing it blurs it again
async function addTopic() {
  const topic = newTopic.value?.trim()
  newTopic.value = null
  if (!topic) return
  const known = [...builtinTopics.value, ...ownTopics.value].includes(topic)
  if (known || await saveTopics([...ownTopics.value, topic])) cancelForm.topic = topic
}
async function removeTopic(topic) {
  if (await saveTopics(ownTopics.value.filter((x) => x !== topic)) && cancelForm.topic === topic) cancelForm.topic = ''
}

// the AI writes the message from the conversation with the company, as a new site message (nothing is sent). The reason
// chosen below is not passed on: the site does not show it to the company
const drafting = ref(false)
let draftNo = 0
async function draftMessage() {
  if (drafting.value) return
  const no = ++draftNo
  const { topic } = cancelForm
  const points = cancelForm.points.trim()
  drafting.value = true
  try {
    const instruction = [
      t('siteAction.cancelAsk'),
      topic && t('siteAction.cancelAskTopic', { topic }),
      points && t('siteAction.cancelAskPoints', { points }),
    ].filter(Boolean).join('\n')
    const { body } = await api.replyDraft(props.offer.id, { kind: 'message', ref_id: null, instruction })
    if (no !== draftNo) return
    cancelForm.before = cancelForm.message
    cancelForm.message = body
  } catch (e) {
    if (no === draftNo) toast(e.message, 'err')
  } finally {
    if (no === draftNo) drafting.value = false
  }
}
function undoDraft() {
  Object.assign(cancelForm, { message: cancelForm.before, before: null })
}

async function cancelApproval() {
  const ok = await confirmDialog(t('siteAction.cancelConfirm', { company: props.offer.company, site: info.value.site }), {
    title: t('siteAction.cancelTitle'), okText: t('siteAction.cancelSubmit'), danger: true,
  })
  if (!ok) return
  const data = { action: 'cancel', contact: cancelForm.contact, reason: cancelForm.reason, detail: cancelForm.message.trim() }
  if (await start(data)) cancelForm.open = false
}
</script>

<template>
  <div v-if="shown" class="card site-action" :class="{ waiting: info.waiting }">
    <div class="sa-main">
      <div class="sa-text">
        <strong>{{ title }}</strong>
        <span v-if="info.waiting && deadline" class="muted small">{{ deadline }}</span>
      </div>
      <div v-if="canAnswer" class="sa-buttons">
        <button v-if="can('decline')" class="btn" :disabled="submitting" @click="openDecline">{{ $t('siteAction.decline') }}</button>
        <button v-if="can('approve')" class="btn primary" :disabled="submitting" @click="approve">{{ approveLabel }}</button>
      </div>
      <div v-else-if="canCancel" class="sa-buttons">
        <button class="btn danger" :disabled="submitting" @click="openCancel">{{ $t('siteAction.cancel') }}</button>
      </div>
    </div>
    <div v-if="lastShown" class="sa-last" :class="last.status">
      <span class="state">{{ lastText() }}</span>
      <span v-if="lastReasons" class="muted small">{{ $t('siteAction.reasonShort', { reason: lastReasons }) }}</span>
      <div v-if="last.status === 'failed'" class="err">{{ lastError }}</div>
    </div>

    <Modal v-if="approveForm.open" :title="$t('siteAction.acceptDialog', { company: offer.company, what: approveLabel })" width="520px" @close="approveForm.open = false">
      <fieldset v-if="approveCfg.choices.length" class="reasons">
        <legend>{{ $t('siteAction.acceptChoice') }}<em>*</em></legend>
        <label v-for="c in approveCfg.choices" :key="c.value" class="reason">
          <input v-model="approveForm.choice" type="radio" name="accept-choice" :value="c.value" />
          <span>{{ siteLabel(c.label) }}</span>
        </label>
      </fieldset>
      <label v-if="approveCfg.message" class="field">
        <span>{{ $t('siteAction.acceptMessage') }}</span>
        <textarea v-model="approveForm.message" class="textarea" rows="5" maxlength="2000" :placeholder="$t('siteAction.acceptMessageHint')" />
      </label>
      <template #footer>
        <button class="btn" @click="approveForm.open = false">{{ $t('common.cancel') }}</button>
        <button class="btn primary" :disabled="submitting || (approveCfg.choices.length && !approveForm.choice)" @click="sendApprove">{{ approveLabel }}</button>
      </template>
    </Modal>

    <Modal v-if="declineForm.open" :title="$t('siteAction.declineDialog', { company: offer.company })" width="560px" @close="declineForm.open = false">
      <fieldset class="reasons" :class="{ multi: cfg.multi }">
        <legend>{{ cfg.multi ? $t('siteAction.reasonMulti') : $t('siteAction.reason') }}<em>*</em></legend>
        <div v-for="r in cfg.items" :key="r.value" class="reason-block" :class="{ on: isPicked(r) && r.details.length }">
          <label class="reason">
            <input
              :type="cfg.multi ? 'checkbox' : 'radio'" name="decline-reason" :checked="isPicked(r)"
              @change="toggleReason(r, $event.target.checked)"
            />
            <span>{{ siteLabel(r.label) }}</span>
          </label>
          <div v-if="isPicked(r) && r.details.length" class="details">
            <span class="muted small">{{ r.detail_multi ? $t('siteAction.detailsMulti') : $t('siteAction.detailsOne') }}</span>
            <label v-for="d in r.details" :key="d" class="reason">
              <input
                :type="r.detail_multi ? 'checkbox' : 'radio'" :name="`decline-detail-${r.value}`"
                :checked="declineForm.picks[r.value].includes(d)" @change="toggleDetail(r, d, $event.target.checked)"
              />
              <span>{{ siteLabel(d) }}</span>
            </label>
          </div>
        </div>
      </fieldset>
      <label v-if="showText" class="field">
        <span>{{ $t('siteAction.detail') }}</span>
        <textarea v-model="declineForm.detail" class="textarea" rows="4" maxlength="2000" :placeholder="$t('siteAction.detailHint')" />
      </label>
      <template #footer>
        <button class="btn" @click="declineForm.open = false">{{ $t('common.cancel') }}</button>
        <button class="btn danger" :disabled="submitting || !declineReady" @click="decline">{{ $t('siteAction.declineSubmit') }}</button>
      </template>
    </Modal>

    <Modal v-if="cancelForm.open" :title="$t('siteAction.cancelDialog', { company: offer.company })" width="600px" @close="cancelForm.open = false">
      <div class="field gap">
        <label for="cancel-message">{{ $t('siteAction.cancelMessage') }}<em>*</em></label>
        <div class="topics" role="group" :aria-label="$t('siteAction.cancelTopic')">
          <button
            v-for="x in builtinTopics" :key="x" type="button" class="topic" :class="{ on: cancelForm.topic === x }"
            :aria-pressed="cancelForm.topic === x" @click="pickTopic(x)"
          >{{ x }}</button>
          <span v-for="x in ownTopics" :key="`own-${x}`" class="topic own" :class="{ on: cancelForm.topic === x }">
            <button type="button" :aria-pressed="cancelForm.topic === x" @click="pickTopic(x)">{{ x }}</button>
            <button
              type="button" class="x" :title="$t('siteAction.cancelTopicRemove', { topic: x })"
              :aria-label="$t('siteAction.cancelTopicRemove', { topic: x })" @click="removeTopic(x)"
            >×</button>
          </span>
          <input
            v-if="newTopic !== null" ref="newTopicEl" v-model="newTopic" class="topic new" maxlength="100" :aria-label="$t('siteAction.cancelTopicAdd')"
            @keydown.enter.prevent="$event.isComposing || addTopic()" @keydown.esc.stop.prevent="newTopic = null" @blur="addTopic"
          />
          <button v-else-if="ownTopics.length < 30" type="button" class="topic add" @click="typeTopic">＋ {{ $t('siteAction.cancelTopicAdd') }}</button>
        </div>
        <div class="ai-row">
          <input
            v-model="cancelForm.points" class="input" maxlength="500" :title="$t('siteAction.cancelPoints')" :aria-label="$t('siteAction.cancelPoints')"
            @keydown.enter.prevent="$event.isComposing || draftMessage()"
          />
          <button v-if="cancelForm.before !== null" type="button" class="btn" :disabled="drafting" @click="undoDraft">{{ $t('siteAction.cancelUndo') }}</button>
          <button type="button" class="btn primary" :disabled="drafting" @click="draftMessage">
            ✦ {{ drafting ? $t('siteAction.cancelGenerating') : $t(cancelForm.before === null ? 'siteAction.cancelGenerate' : 'siteAction.cancelRegenerate') }}
          </button>
        </div>
        <textarea
          id="cancel-message" v-model="cancelForm.message" class="textarea" rows="8" maxlength="2000" :readonly="drafting"
        />
        <span v-if="/〇〇|○○/.test(cancelForm.message)" class="left">{{ $t('reply.placeholderLeft') }}</span>
      </div>
      <fieldset v-for="q in questions" :key="q.key" class="reasons multi">
        <legend>{{ q.title }}<em>*</em></legend>
        <div v-for="i in q.items" :key="i.value" class="reason-block" :class="{ on: cancelForm[q.key].value === i.value && (i.details.length || i.text) }">
          <label class="reason">
            <input type="radio" :name="`cancel-${q.key}`" :checked="cancelForm[q.key].value === i.value" @change="pickAnswer(q.key, i.value)" />
            <span>{{ siteLabel(i.label) }}</span>
          </label>
          <template v-if="cancelForm[q.key].value === i.value">
            <div v-if="i.details.length" class="details">
              <span class="muted small">{{ $t('siteAction.cancelDetails') }}</span>
              <label v-for="d in i.details" :key="d.value" class="reason">
                <input v-model="cancelForm[q.key].details" type="checkbox" :value="d.value" />
                <span>{{ siteLabel(d.label) }}</span>
              </label>
            </div>
            <textarea
              v-if="opensText(i, cancelForm[q.key])" v-model="cancelForm[q.key].text" class="textarea other-text" rows="2" maxlength="1000"
              :aria-label="$t('siteAction.cancelText')"
            />
          </template>
        </div>
      </fieldset>
      <template #footer>
        <button class="btn" @click="cancelForm.open = false">{{ $t('common.cancel') }}</button>
        <button class="btn danger" :disabled="submitting || drafting || !cancelReady" @click="cancelApproval">{{ $t('siteAction.cancelSubmit') }}</button>
      </template>
    </Modal>
  </div>
</template>

<style scoped>
.site-action { padding: 12px 16px; }
.site-action.waiting { border-color: color-mix(in srgb, var(--warn) 45%, var(--border)); }
.sa-main { display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.sa-text { flex: 1; min-width: 0; display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }
.sa-buttons { display: flex; gap: 8px; }
.sa-last { margin-top: 8px; display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.state { padding: 0 8px; border-radius: 999px; font-size: 11.5px; line-height: 20px; background: var(--accent-soft); color: var(--accent); }
.sending .state, .pending .state { background: color-mix(in srgb, var(--warn) 16%, transparent); color: var(--warn); }
.sent .state { background: color-mix(in srgb, var(--ok) 16%, transparent); color: var(--ok); }
.failed .state { background: var(--danger-soft); color: var(--danger); }
.err { flex-basis: 100%; font-size: 12px; line-height: 1.6; color: var(--danger); overflow-wrap: anywhere; }
.reasons { border: 0; margin: 0 0 14px; padding: 0; display: grid; grid-template-columns: 1fr 1fr; gap: 6px 14px; }
.reasons.multi { grid-template-columns: 1fr; gap: 6px; }
.reason-block.on { padding: 6px 10px 8px; border: 1px solid var(--border); border-radius: var(--radius); }
.details { display: grid; grid-template-columns: 1fr 1fr; gap: 4px 14px; margin: 6px 0 0 22px; }
.details > .muted { grid-column: 1 / -1; }
.reasons legend { margin-bottom: 8px; font-size: 13px; font-weight: 500; }
.reasons legend em, .field em { color: var(--danger); font-style: normal; margin-left: 2px; }
.reason { display: flex; align-items: flex-start; gap: 6px; font-size: 13px; line-height: 1.5; cursor: pointer; }
.reason input { margin-top: 3px; }
.field { display: flex; flex-direction: column; gap: 6px; font-size: 13px; }
.field.gap { margin-bottom: 14px; }
.topics { display: flex; flex-wrap: wrap; gap: 6px; }
.topic {
  display: inline-flex; align-items: center; max-width: 100%; min-height: 28px; padding: 3px 10px; border: 1px solid var(--border); border-radius: 14px;
  background: var(--surface-2); color: var(--text-2); font: 500 12px/1.5 var(--font); text-align: left; overflow-wrap: anywhere;
}
button.topic, .topic button { cursor: pointer; }
.topic:hover { color: var(--text); }
.topic.on { border-color: var(--accent); background: var(--accent-soft); color: var(--accent); }
.topic.own { padding-right: 4px; }
.topic button { border: 0; padding: 0; background: none; color: inherit; font: inherit; text-align: left; }
.topic .x { flex: none; width: 20px; margin-left: 2px; text-align: center; opacity: .6; }
.topic .x:hover { opacity: 1; }
.topic.add { border-style: dashed; background: none; }
.topic.new { width: 200px; color: var(--text); }
.ai-row { display: flex; gap: 8px; }
.ai-row .input { flex: 1; min-width: 0; }
.ai-row .btn { flex: none; }
.left { font-size: 12px; color: var(--warn); }
.other-text { margin: 6px 0 0 22px; width: calc(100% - 22px); }
@media (max-width: 560px) { .reasons, .details { grid-template-columns: 1fr; } }
</style>
