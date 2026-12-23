<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import AddressInput from './AddressInput.vue'
import AttachButton from './AttachButton.vue'
import DatePicker from './DatePicker.vue'
import MailFiles from './MailFiles.vue'
import MailQuote from './MailQuote.vue'
import Modal from './Modal.vue'
import OfferFilePicker from './OfferFilePicker.vue'
import { api } from '../api'
import { analyses, loadAnalysis } from '../analysis'
import { confirmDialog } from '../confirm'
import { formatDateTime, isoDate, localNow } from '../constants'
import { renderGuide } from '../guideMarkdown'
import { currentLocale } from '../i18n'
import { jaLabel } from '../jaLabels'
import { useMailFiles } from '../mailFiles'
import { announceQueued, followMail, refreshOutbox } from '../outbox'
import { toast } from '../toast'

// An AI reply in two steps. First the user says what they want to answer (optional: without points the AI works out the
// answer from the conversation, both channels and the company's AI 分析). Then the draft can be edited by hand, fine-tuned by
// the AI as the user asks (the whole of it, or only the part selected in it; each change can be undone), or written again from
// changed points; beside it 询问 AI answers questions about the draft without changing it. Nothing goes out until the user confirms, at once or at a time they pick. Once there is a draft it is kept by
// itself while it is written, as the mail page does (the 回复发送 list opens it again with saved); closing keeps it, 舍弃 throws
// it away, and queuing it removes that draft. A mail is answered as Gmail's 回复 does it (mail_reply.py):
// to the Reply-To of the mail, 全部回复 when it went to more people, Cc / Bcc, files, the mail answered quoted under the text
const props = defineProps({
  offerId: { type: Number, required: true },
  company: { type: String, default: '' },
  kind: { type: String, required: true }, // 'mail' | 'message'
  refId: { type: Number, default: null }, // the mail / message that is answered; null = a new mail / message to the company
  actionId: { type: String, default: null }, // a to-do of the AI 分析 this one does (关联待办): AI writes it around that to-do
  saved: { type: Object, default: null }, // a saved draft (outbox row, status 'draft') opened to go on writing
})
const emit = defineEmits(['close'])
const { t } = useI18n()

const linked = ref(props.saved?.draft?.action_id ?? props.actionId ?? '') // the to-do linked; confirmed once the mail / message has gone out
// the open to-dos of the company a new mail / message can be about
const todos = computed(() => (analyses[props.offerId]?.actions ?? []).filter((a) => !a.confirmed_at || a.id === linked.value))
// what POST /reply/draft returned; null while the first step is showing (a saved draft opens on the second)
const draft = ref(props.saved ? { from: '', site: '', profile_missing: [] } : null)
const instruction = ref(props.saved?.draft?.instruction ?? '') // what the user wants to reply
// what the AI wrote and the 微调 asked of it since: sent along with the reply, so that what the user changed teaches the AI
// their way of writing (写信习惯, mail_style.py)
const aiDraft = ref(props.saved?.draft?.ai_draft ?? '')
const tunes = ref(props.saved?.draft?.ai_tunes ?? [])
const form = reactive({
  to: props.saved?.to_addr ?? '', cc: props.saved?.cc_addr ?? '', bcc: props.saved?.bcc_addr ?? '',
  subject: props.saved?.subject ?? '', body: props.saved?.body ?? '',
})
const draftId = ref(props.saved?.id ?? null) // the saved draft this is (each save updates it)
const savedAt = ref(props.saved?.send_at ?? null) // when the draft was last kept
// what Gmail's 回复 starts with for the mail answered (GET /mail/{id}/compose, or the draft's own answer): the quote, whether
// 全部回复 reaches more people, From with the name
const info = ref(null)
const replyMode = ref('reply') // 'reply' | 'replyAll'
// the mail answered: the one this dialog was opened for, or (写邮件) one the user links to it — the mail then goes out in that
// mail's thread with it quoted under the text, as an answer to it
const answering = ref(props.refId)
const companyMails = ref([]) // what 写邮件 can link to
const showCc = ref(!!form.cc)
const showBcc = ref(!!form.bcc)
const contacts = ref([])
const { files, total, tooBig, add, remove, payload, dragging, drop } = useMailFiles(props.saved?.attachments ?? [])
const picking = ref(false) // the files of the company's 图片 / 视频 / 文件 tab are being picked from
const saving = ref(false)
const regenerating = ref(false)
const submitting = ref(false)
const asking = ref(null)
const bodyEl = ref(null)
const tweak = ref('') // what the user wants changed in the draft
const tweaking = ref(false)
const selection = ref('') // the part of the body selected when the fine-tune was asked for: only it is rewritten
const history = ref([]) // bodies before each AI change, newest last
const busy = computed(() => regenerating.value || tweaking.value)
const PRESETS = ['concise', 'polite', 'natural', 'confirm', 'thanks']

const mode = ref('now') // 'now' | 'later'
const when = reactive({ date: isoDate(new Date(Date.now() + 86400000)), time: '09:00' })
const sendAt = computed(() => `${when.date}T${when.time}:00`)
const past = computed(() => mode.value === 'later' && (!when.date || !when.time || sendAt.value.slice(0, 16) <= localNow()))
const leftover = computed(() => /〇〇|○○/.test(form.body)) // a blank the AI left for the user to fill
const ready = computed(() => !!form.body.trim() && !past.value
  && (props.kind !== 'mail' || ([form.to, form.cc, form.bcc].some((v) => v.trim()) && !!form.subject.trim() && !tooBig.value)))
const hasPoints = computed(() => !!instruction.value.trim())
const compose = computed(() => props.refId == null)
const mailLabel = (m) => `${formatDateTime(m.sent_at)}  ${m.sent ? t('mail.card.mine') : m.sender_name || m.sender_addr} · ${m.subject || t('mail.row.noSubject')}`
// the texts that differ between a reply and a new mail / message (reply.compose.*)
const tx = (key, params) => t(compose.value ? `reply.compose.${props.kind}.${key}` : `reply.${key}`, params)
const shownSelection = computed(() => (selection.value.length > 60 ? `${selection.value.slice(0, 60)}…` : selection.value))

// what the signature is made from, as the エントリーシート 基本情報 names it (shown through jaLabel); the draft says which of it
// was not filled in. A site message is signed with the name only
const PROFILE_LABELS = { name: '氏名', university: '学校名', faculty: '学部・学科' }
const profileMissing = computed(() =>
  (draft.value?.profile_missing ?? []).filter((k) => props.kind === 'mail' || k === 'name')
    .map((k) => jaLabel(PROFILE_LABELS[k])).join(currentLocale() === 'en' ? ', ' : '、'),
)

onMounted(() => {
  asking.value?.focus()
  if (!(props.offerId in analyses)) loadAnalysis(props.offerId)
  if (props.kind !== 'mail') return
  api.mailContacts().then((c) => (contacts.value = c)).catch(() => {}) // no suggestions: the fields still work
  // a saved draft keeps its receivers; only the quote and the 全部回复 switch are looked up again
  if (props.saved && answering.value != null) api.mailCompose(answering.value, 'reply').then((r) => (info.value = r)).catch(() => {})
  if (compose.value) {
    api.listMail({ view: 'assigned', offer_id: props.offerId, limit: 100 }).then((r) => (companyMails.value = r.items)).catch(() => {})
  }
})

// 回复 ⇄ 全部回复, as Gmail's arrow menu in the answer: only the receivers change
const switching = ref(false)
async function setReplyMode(next) {
  if (next === replyMode.value || switching.value) return
  switching.value = true
  try {
    const r = await api.mailCompose(answering.value, next)
    Object.assign(form, { to: r.to, cc: r.cc })
    showCc.value = showCc.value || !!r.cc
    replyMode.value = next
  } catch (e) {
    toast(e.message, 'err')
  } finally {
    switching.value = false
  }
}

// the first call opens the draft; later ones write the body again from the points as they stand now
async function generate() {
  if (busy.value) return
  regenerating.value = true
  try {
    const next = await api.replyDraft(props.offerId, {
      kind: props.kind, ref_id: answering.value, instruction: instruction.value.trim(), action_id: linked.value || null,
    })
    if (!draft.value) {
      Object.assign(form, { to: next.to, cc: next.cc ?? '', subject: next.subject })
      showCc.value = !!form.cc
    } else if (form.body !== next.body) history.value.push(form.body)
    if (props.kind === 'mail' && (next.quote || next.from)) info.value = next
    draft.value = next
    aiDraft.value = next.body
    tunes.value = []
    form.body = next.body
    selection.value = ''
  } catch (e) {
    toast(e.message, 'err')
  } finally {
    regenerating.value = false
  }
}

// the text selected in the body (kept while the user types the request: the textarea loses its selection on blur)
function trackSelection() {
  const el = bodyEl.value
  if (!el || document.activeElement !== el) return
  selection.value = el.selectionEnd > el.selectionStart ? form.body.slice(el.selectionStart, el.selectionEnd) : ''
}

// the AI changes the draft as it stands (hand edits included) as the user asks; only the selected part when there is one
async function fineTune(preset) {
  const ask = preset ? t(`reply.preset.${preset}`) : tweak.value.trim()
  if (!ask || busy.value || !form.body.trim()) return
  const part = selection.value && form.body.includes(selection.value) ? selection.value : ''
  tweaking.value = true
  try {
    const next = await api.replyDraft(props.offerId, {
      kind: props.kind, ref_id: answering.value, instruction: ask, current: form.body, selection: part, action_id: linked.value || null,
    })
    if (next.body !== form.body) {
      history.value.push(form.body)
      form.body = next.body
    }
    if (!preset) tweak.value = ''
    selection.value = ''
    tunes.value = [...tunes.value, part ? `${ask}（${t('reply.onlySelection')}「${part.slice(0, 40)}」）` : ask]
    toast(part ? t('reply.tweakedPart') : t('reply.tweaked'))
  } catch (e) {
    toast(e.message, 'err')
  } finally {
    tweaking.value = false
  }
}

// ---- 询问 AI: questions beside the draft (wording, dates, what the company meant), answered from the conversation, the
// company and the draft as it stands; the draft itself is not touched. The questions live in the dialog only ----

const qa = ref([]) // [{role: 'user' | 'assistant', content, model}]
const question = ref('')
const questioning = ref(false)
const qaList = ref(null)
const qaHtml = (text) => renderGuide(text, { link: (href) => ({ href, external: true }), image: () => null, alert: (type) => type }).html

async function askAi() {
  const q = question.value.trim()
  if (!q || questioning.value) return
  const before = qa.value.map(({ role, content }) => ({ role, content }))
  qa.value = [...qa.value, { role: 'user', content: q }]
  question.value = ''
  questioning.value = true
  scrollQa()
  try {
    const r = await api.replyAsk(props.offerId, {
      kind: props.kind, ref_id: answering.value, current: form.body, question: q, history: before, action_id: linked.value || null,
    })
    qa.value = [...qa.value, { role: 'assistant', content: r.text, model: r.model }]
  } catch (e) {
    toast(e.message, 'err')
    qa.value = qa.value.slice(0, -1) // the question was not answered: it is back in the box
    if (!question.value) question.value = q
  } finally {
    questioning.value = false
    scrollQa()
  }
}

function onQaKey(e) {
  if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
    e.preventDefault()
    askAi()
  }
}

async function scrollQa() {
  await nextTick()
  if (qaList.value) qaList.value.scrollTop = qaList.value.scrollHeight
}

async function copyAnswer(text) {
  try {
    await navigator.clipboard.writeText(text)
    toast(t('offerDetail.ask.copied'))
  } catch (e) {
    toast(e.message, 'err')
  }
}

function undo() {
  if (!history.value.length) return
  form.body = history.value.pop()
  selection.value = ''
}

// ---- the draft, kept by itself once there is one (the points and the linked to-do too) ----

const AUTOSAVE = 2000 // ms after the last change
const snapshot = () => JSON.stringify([form, instruction.value, linked.value, answering.value, aiDraft.value, tunes.value,
  files.value.map((f) => `${f.name}/${f.size}`)])
let lastSaved = snapshot() // what is kept (or, before the first save, what the dialog opened with)
const changed = () => snapshot() !== lastSaved

let again = false
let pending = null // the save under way: sending waits for it, so that it does not leave a second draft behind
function saveDraft() {
  if (saving.value) {
    again = true
    return pending
  }
  if (!draft.value || !changed() || submitting.value) return Promise.resolve()
  saving.value = true
  pending = keep()
  return pending
}

async function keep() {
  const state = snapshot()
  try {
    const data = {
      kind: props.kind, ref_id: answering.value, to_addr: form.to, cc_addr: form.cc, bcc_addr: form.bcc, subject: form.subject,
      body: form.body, ...(await payload()), instruction: instruction.value, action_id: linked.value || null,
      ai_draft: aiDraft.value, ai_tunes: tunes.value,
    }
    const row = draftId.value ? await api.updateDraft(draftId.value, data) : await api.saveDraft(props.offerId, data)
    draftId.value = row.id
    savedAt.value = row.send_at
    // the files are kept by the server now: not sent again (the ones added meanwhile stay new)
    const fresh = files.value.filter((f) => !f.saved && !row.attachments.some((a) => a.name === f.name && a.size === f.size))
    files.value = [...row.attachments.map((f) => ({ ...f, saved: true })), ...fresh]
    lastSaved = state // a change made while it was being kept is kept by the next save
    refreshOutbox(props.offerId)
  } catch (e) {
    toast(e.message, 'err')
  } finally {
    saving.value = false
    pending = null
    if (again) {
      again = false
      await saveDraft()
    }
  }
}

let timer
watch([form, instruction, linked, answering, tunes, () => files.value.length], () => {
  clearTimeout(timer)
  if (draft.value) timer = setTimeout(saveDraft, AUTOSAVE)
}, { deep: true })
onBeforeUnmount(() => clearTimeout(timer))

async function discard() {
  if (!(await confirmDialog(t('mail.compose.discardConfirm'), { title: t('mail.compose.discardTitle'), okText: t('mail.compose.discard'), danger: true }))) return
  clearTimeout(timer)
  await pending
  if (draftId.value) {
    try {
      await api.deleteOutbox(draftId.value)
    } catch (e) {
      return toast(e.message, 'err')
    }
    refreshOutbox(props.offerId)
  }
  toast(t('mail.compose.discarded'))
  emit('close')
}

async function submit() {
  clearTimeout(timer)
  submitting.value = true
  try {
    await pending // a draft being created now is the one this reply becomes
    const row = await api.createOutbox(props.offerId, {
      kind: props.kind,
      ref_id: answering.value,
      to_addr: form.to.trim(),
      cc_addr: form.cc.trim(),
      bcc_addr: form.bcc.trim(),
      subject: form.subject.trim(),
      ...(props.kind === 'mail' ? await payload() : {}),
      body: form.body,
      ai_draft: aiDraft.value,
      ai_tunes: tunes.value,
      send_at: mode.value === 'later' ? sendAt.value : null,
      draft_id: draftId.value,
      action_id: linked.value || null, // confirmed by the server once the reply has gone out
    })
    // sent now: it waits the 撤销发送 time first, and 撤销 puts it back on the list as a draft
    if (mode.value === 'later') {
      toast(t('reply.queuedLater', { time: `${when.date} ${when.time}` }))
      followMail(row)
    } else announceQueued(row, () => refreshOutbox(props.offerId))
    await refreshOutbox(props.offerId)
    emit('close')
  } catch (e) {
    toast(e.message, 'err')
  } finally {
    submitting.value = false
  }
}

// closing keeps the draft as it stands; before there is one, a click beside the dialog or Esc must not throw away typed points
async function close() {
  if (submitting.value) return
  clearTimeout(timer)
  if (draft.value) {
    if (changed()) {
      await saveDraft()
      await pending // a save that was under way, and the one after it
      if (changed()) return // could not be kept: the dialog stays open with the error shown
      toast(t('mail.compose.keptDraft'))
    }
  } else if (hasPoints.value
    && !(await confirmDialog(t('reply.discardConfirm'), { title: t('reply.discardTitle'), okText: t('reply.discardOk'), danger: true }))) return
  emit('close')
}
</script>

<template>
  <Modal :title="tx('title', { company })" :width="draft ? '1180px' : '700px'" @close="close">
    <!-- step 1: what the user wants to reply -->
    <div v-if="!draft" class="form">
      <!-- 写邮件 can be about one of the company's mails: it then goes out in that mail's thread, the mail quoted under it -->
      <label v-if="compose && kind === 'mail' && companyMails.length" class="field">
        <span>{{ $t('reply.linkMail') }}</span>
        <select v-model="answering" class="select">
          <option :value="null">{{ $t('reply.noLinkMail') }}</option>
          <option v-for="m in companyMails" :key="m.id" :value="m.id">{{ mailLabel(m) }}</option>
        </select>
      </label>
      <label v-if="todos.length || linked" class="field">
        <span>{{ $t('reply.linkAction') }}</span>
        <select v-model="linked" class="select">
          <option value="">{{ $t('reply.noAction') }}</option>
          <option v-for="a in todos" :key="a.id" :value="a.id">{{ a.title }}{{ a.due ? `（${a.due.replace('T', ' ')}）` : '' }}</option>
        </select>
      </label>
      <label class="field">
        <span>{{ tx('ask') }}</span>
        <textarea
          ref="asking" v-model="instruction" class="textarea" rows="6"
          @keydown.ctrl.enter.prevent="generate" @keydown.meta.enter.prevent="generate"
        />
      </label>
    </div>

    <!-- step 2: the draft — the mail on the left, what the AI does with it and when it goes out on the right -->
    <div v-else class="split" v-on="kind === 'mail' ? drop : {}">
      <div class="form">
        <template v-if="kind === 'mail'">
          <!-- Gmail's arrow menu in an answer: 回复 ⇄ 全部回复, when the mail went to more people than its sender -->
          <div v-if="answering != null && info?.reply_all" class="seg modes">
            <button type="button" :class="{ on: replyMode === 'reply' }" :disabled="switching" @click="setReplyMode('reply')">↩ {{ $t('mail.row.reply') }}</button>
            <button type="button" :class="{ on: replyMode === 'replyAll' }" :disabled="switching" @click="setReplyMode('replyAll')">↩↩ {{ $t('mail.row.replyAll') }}</button>
          </div>
          <div class="field">
            <span class="head-row">
              {{ $t('reply.to') }}
              <span class="toggles">
                <button v-if="!showCc" type="button" class="link" @click="showCc = true">{{ $t('mail.compose.cc') }}</button>
                <button v-if="!showBcc" type="button" class="link" @click="showBcc = true">{{ $t('mail.compose.bcc') }}</button>
              </span>
            </span>
            <AddressInput v-model="form.to" :contacts="contacts" />
          </div>
          <div v-if="showCc" class="field"><span>{{ $t('mail.compose.cc') }}</span><AddressInput v-model="form.cc" :contacts="contacts" /></div>
          <div v-if="showBcc" class="field"><span>{{ $t('mail.compose.bcc') }}</span><AddressInput v-model="form.bcc" :contacts="contacts" /></div>
          <label class="field"><span>{{ $t('reply.subject') }}</span><input v-model="form.subject" class="input" /></label>
        </template>

        <div class="field">
          <span class="body-head">
            {{ tx('body') }}
            <button v-if="history.length" type="button" class="btn ghost sm" :disabled="busy" @click="undo">↶ {{ $t('reply.undo') }}</button>
          </span>
          <textarea
            ref="bodyEl" v-model="form.body" class="textarea" rows="18" :readonly="busy"
            @select="trackSelection" @mouseup="trackSelection" @keyup="trackSelection"
          />
        </div>
        <template v-if="kind === 'mail'">
          <MailQuote v-if="answering != null && info?.quote" :quote="info.quote" />
          <MailFiles :files="files" :total="total" :too-big="tooBig" :dragging="dragging" @remove="remove" />
        </template>
        <p v-if="leftover" class="warn">{{ $t('reply.placeholderLeft') }}</p>
        <p v-if="profileMissing" class="warn">
          {{ $t('reply.profileMissing', { items: profileMissing }) }}
          <RouterLink to="/entry-sheets" target="_blank" class="goto">{{ $t('reply.openSheet') }}</RouterLink>
        </p>
      </div>

      <aside class="side">
        <section class="panel">
          <div class="panel-head">✦ {{ $t('reply.tune') }}</div>
          <p v-if="selection" class="sel">
            {{ $t('reply.onlySelection') }}「{{ shownSelection }}」
            <button type="button" class="link" @click="selection = ''">{{ $t('reply.wholeDraft') }}</button>
          </p>
          <div class="presets">
            <button v-for="p in PRESETS" :key="p" type="button" class="chip" :disabled="busy || submitting" @click="fineTune(p)">
              {{ $t(`reply.presetLabel.${p}`) }}
            </button>
          </div>
          <textarea
            v-model="tweak" class="textarea" rows="3"
            @keydown.ctrl.enter.prevent="fineTune()" @keydown.meta.enter.prevent="fineTune()"
          />
          <div class="actions">
            <button type="button" class="btn sm" :disabled="!tweak.trim() || busy || submitting" @click="fineTune()">
              {{ tweaking ? $t('reply.tuning') : $t('reply.tuneDo') }}
            </button>
          </div>
        </section>

        <section class="panel">
          <div class="panel-head qa-head">
            ✦ {{ $t('reply.askAi.title') }}
            <button v-if="qa.length && !questioning" type="button" class="link" @click="qa = []">{{ $t('reply.askAi.clear') }}</button>
          </div>
          <div v-if="qa.length" ref="qaList" class="qa">
            <template v-for="(m, i) in qa" :key="i">
              <div v-if="m.role === 'user'" class="qa-q">{{ m.content }}</div>
              <div v-else class="qa-a">
                <!-- eslint-disable-next-line vue/no-v-html -- renderGuide escapes all text -->
                <div class="md" v-html="qaHtml(m.content)" />
                <div class="qa-meta muted">
                  <span>{{ m.model }}</span>
                  <button type="button" class="link" @click="copyAnswer(m.content)">{{ $t('offerDetail.ask.copy') }}</button>
                </div>
              </div>
            </template>
            <div v-if="questioning" class="qa-a muted">{{ $t('reply.askAi.thinking') }}</div>
          </div>
          <textarea
            v-model="question" class="textarea" rows="2" maxlength="2000" :placeholder="$t('reply.askAi.placeholder')"
            @keydown="onQaKey"
          />
          <div class="actions">
            <button type="button" class="btn sm" :disabled="!question.trim() || questioning" @click="askAi">
              {{ questioning ? $t('reply.askAi.asking') : $t('reply.askAi.send') }}
            </button>
          </div>
        </section>

        <section class="panel">
          <div class="panel-head">{{ tx('instruction') }}</div>
          <textarea
            v-model="instruction" class="textarea" rows="3"
            @keydown.ctrl.enter.prevent="generate" @keydown.meta.enter.prevent="generate"
          />
          <div class="actions">
            <button type="button" class="btn sm" :disabled="busy || submitting" @click="generate">
              {{ regenerating ? $t('reply.regenerating') : $t('reply.regenerate') }}
            </button>
          </div>
        </section>

        <section class="panel">
          <div class="panel-head">{{ $t('reply.when') }}</div>
          <div class="when">
            <div class="seg">
              <button type="button" :class="{ on: mode === 'now' }" @click="mode = 'now'">{{ $t('reply.now') }}</button>
              <button type="button" :class="{ on: mode === 'later' }" @click="mode = 'later'">{{ $t('reply.later') }}</button>
            </div>
            <template v-if="mode === 'later'">
              <DatePicker v-model="when.date" class="date" :clearable="false" :min="isoDate(new Date())" />
              <input v-model="when.time" type="time" class="input time" />
            </template>
          </div>
          <p v-if="past" class="warn">{{ $t('reply.pastTime') }}</p>
          <p class="muted route">
            <template v-if="kind === 'mail'">{{ info?.from || draft.from ? $t('reply.fromMail', { from: info?.from || draft.from }) : '' }}</template>
            <template v-else-if="draft.site">{{ $t('reply.viaSite', { site: draft.site, company }) }}</template>
          </p>
        </section>
      </aside>
    </div>

    <template #footer>
      <template v-if="draft">
        <AttachButton v-if="kind === 'mail'" :disabled="submitting" @files="add" @company="picking = true" />
        <button type="button" class="btn ghost" :disabled="submitting" :title="$t('reply.discardHint')" @click="discard">🗑 {{ $t('mail.compose.discard') }}</button>
        <span class="spacer" />
        <span v-if="saving || (savedAt && draftId)" class="muted state">
          {{ saving ? $t('mail.compose.saving') : $t('mail.compose.savedAt', { time: formatDateTime(savedAt).slice(-5) }) }}
        </span>
      </template>
      <button v-else type="button" class="btn ghost" @click="close">{{ $t('common.cancel') }}</button>
      <button v-if="!draft" type="button" class="btn primary" :disabled="regenerating" @click="generate">
        {{ regenerating ? $t('reply.drafting') : hasPoints || linked ? tx('generate') : tx('generateAuto') }}
      </button>
      <button v-if="draft" type="button" class="btn primary" :disabled="!ready || submitting || busy" @click="submit">
        {{ submitting ? $t('reply.submitting') : mode === 'later' ? $t('reply.confirmLater') : $t('reply.confirmNow') }}
      </button>
    </template>
    <OfferFilePicker v-if="picking" :offer-id="offerId" :files="files" @pick="add" @close="picking = false" />
  </Modal>
</template>

<style scoped>
.form { position: relative; display: flex; flex-direction: column; gap: 14px; min-width: 0; }
.split { position: relative; display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr); gap: 20px; align-items: start; }
/* the AI and sending controls stay in view while the mail is scrolled */
.side { position: sticky; top: 0; display: flex; flex-direction: column; gap: 12px; min-width: 0; }
.panel {
  display: flex; flex-direction: column; gap: 10px; padding: 12px 14px;
  border: 1px solid var(--border); border-radius: var(--radius-sm); background: var(--surface-2);
}
.panel-head { font-size: 13px; font-weight: 600; color: var(--text); }
.actions { display: flex; justify-content: flex-end; }
.modes { align-self: flex-start; }
.head-row { display: flex; align-items: center; justify-content: space-between; }
.toggles { display: flex; gap: 10px; }
.toggles .link { padding: 0; }
.spacer { flex: 1; }
.state { align-self: center; font-size: 12px; }
.warn { margin: -6px 0 0; font-size: 12px; color: var(--warn); }
.warn .goto { margin-left: 6px; color: var(--accent); }
.warn .goto:hover { text-decoration: underline; }
.route { margin: 0; font-size: 12px; overflow-wrap: anywhere; }
.route:empty { display: none; }
.body-head { display: flex; align-items: center; justify-content: space-between; }
.presets { display: flex; flex-wrap: wrap; gap: 6px; }
.chip {
  height: 26px; padding: 0 10px; border: 1px solid var(--border-strong); border-radius: 13px; background: transparent;
  color: var(--text-2); font: 12px var(--font); cursor: pointer;
}
.chip:hover:not(:disabled) { color: var(--accent); border-color: var(--accent); }
.chip:disabled { opacity: 0.5; cursor: default; }
.sel { margin: 0; font-size: 12px; color: var(--accent); word-break: break-all; }
.link { border: 0; background: none; padding: 0 0 0 6px; color: var(--text-2); font-size: 12px; cursor: pointer; text-decoration: underline; }
.qa-head { display: flex; align-items: center; justify-content: space-between; }
.qa { display: flex; flex-direction: column; gap: 8px; max-height: 260px; overflow-y: auto; padding-right: 2px; }
.qa-q {
  align-self: flex-end; max-width: 90%; padding: 6px 10px; border-radius: 10px; background: var(--surface-3);
  border: 1px solid var(--border); font-size: 13px; line-height: 1.6; white-space: pre-wrap; overflow-wrap: anywhere;
}
.qa-a { font-size: 13px; line-height: 1.7; overflow-wrap: anywhere; }
.qa-meta { display: flex; gap: 8px; align-items: center; margin-top: 2px; font-size: 11px; }
.qa-meta .link { padding: 0; font-size: 11px; }
.md :deep(> :first-child) { margin-top: 0; }
.md :deep(> :last-child) { margin-bottom: 0; }
.md :deep(p) { margin: 4px 0; }
.md :deep(ul), .md :deep(ol) { margin: 4px 0; padding-left: 20px; }
.md :deep(h1), .md :deep(h2), .md :deep(h3), .md :deep(h4) { margin: 10px 0 4px; font-size: 13px; font-weight: 600; }
.md :deep(code) { padding: 1px 4px; border-radius: 4px; background: var(--surface-3); font: 12px var(--mono); }
.md :deep(blockquote) { margin: 4px 0; padding-left: 10px; border-left: 3px solid var(--border-strong); color: var(--text-2); }
.md :deep(a) { color: var(--accent); }
.when { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; }
.when .date { width: 170px; }
.when .time { width: 110px; }
.seg { display: inline-flex; border: 1px solid var(--border-strong); border-radius: var(--radius-sm); overflow: hidden; }
.seg button {
  height: 32px; padding: 0 14px; border: 0; background: transparent; color: var(--text-2); font: 500 13px var(--font); cursor: pointer;
}
.seg button + button { border-left: 1px solid var(--border-strong); }
.seg button:hover { color: var(--text); }
.seg button.on { background: var(--accent-soft); color: var(--accent); }

@media (max-width: 900px) {
  .split { grid-template-columns: minmax(0, 1fr); }
  .side { position: static; }
}
</style>
