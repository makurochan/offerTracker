<script setup>
import { computed, nextTick, onBeforeUnmount, reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { api } from '../api'
import { toast } from '../toast'
import { confirmDialog } from '../confirm'
import { formatFullTime } from '../constants'
import { renderGuide } from '../guideMarkdown'
import { askItems } from '../askItems'
import { DOC_ACCEPT, docMime } from '../docTypes'
import { base64, fileSize } from '../mailFiles'
import AskToQuestions from './AskToQuestions.vue'
import AttachButton from './AttachButton.vue'
import OfferFilePicker from './OfferFilePicker.vue'

// 询问 AI of the offer detail page (offer_chat.py), laid out like a chat app: the conversations about this company on the
// left, the open one on the right; 新对话 starts an empty one, which is saved with its first question. The AI reads
// everything the app knows of the company with each question; its answer comes in the response of the question, which
// can take a while. Each conversation answers one question at a time, several can wait at once. The open conversation
// is in the address (?c=id), so a reload keeps it; without one the latest opens. One still being answered when it is
// opened is waited for. A question can carry images and documents: picked (📎, from this computer or a company's 文档),
// pasted (a screenshot) or dropped on the conversation. The AI and model it goes to are picked next to the box (the
// signed-in providers' models, the settings page's by default); the choice is remembered in this browser.
// Without an offer it is the 询问 AI page (views/Ask.vue, global_chat.py): conversations about the whole job hunt, which
// the AI answers from an overview of every company; files of 文档 come from a company chosen in the picker and there
// is no 加入要问的事.
const props = defineProps({ offer: { type: Object, default: null } })
const emit = defineEmits(['update:offer'])
const { t } = useI18n()
const route = useRoute()
const router = useRouter()

const POLL_MS = 2500
const SUGGESTIONS = { offer: ['next', 'interview', 'risks', 'followUp'], all: ['week', 'deadlines', 'priority', 'compare'] }
const chats = computed(() => {
  const id = props.offer?.id
  return id == null
    ? { list: api.listChats, get: api.getChat, ask: api.askChat, remove: api.deleteChat, file: (f) => `/api/chats/files/${f.id}` }
    : {
        list: () => api.listOfferChats(id),
        get: (thread) => api.getOfferChat(id, thread),
        ask: (text, thread, files, ai) => api.askOfferChat(id, text, thread, files, ai),
        remove: (thread) => api.deleteOfferChat(id, thread),
        file: (f) => `/api/offers/${id}/chats/files/${f.id}`,
      }
})
const suggestions = computed(() => (props.offer ? SUGGESTIONS.offer : SUGGESTIONS.all))
const suggestion = (k) => t(props.offer ? `offerDetail.ask.suggest.${k}` : `ask.suggest.${k}`)
const threads = ref([])
const activeId = ref(null) // the open conversation; null = a new one
const messages = ref([])
const serverRunning = ref(false) // the open conversation has a question being answered (asked elsewhere or before a reload)
const pending = reactive({}) // conversation id (or 'new') -> the question this page sent and waits for
const pendingFiles = reactive({}) // the same key -> the files sent with it
const loading = ref(false)
const draft = ref('')
const list = ref(null)
const input = ref(null)

const key = (id) => id ?? 'new'
const waiting = computed(() => pending[key(activeId.value)] ?? null)
const busy = computed(() => waiting.value !== null || serverRunning.value)
const running = (th) => th.running || th.id in pending
// a question sent with files only is named by them, as the server titles its conversation
const pendingTitle = (k) => pending[k] || (pendingFiles[k] ?? []).map((f) => f.name).join('、')

// the files of the next question: images and documents (IMAGE_TYPES / DOC_TYPES on the server), 25 MB together
const IMAGE_TYPES = ['image/png', 'image/jpeg', 'image/gif', 'image/webp', 'image/bmp']
const FILES_MB = 25
const ACCEPT = `${IMAGE_TYPES.join(',')},${DOC_ACCEPT}`
const attached = ref([]) // {file, name, type, size, url: an image's preview}
const choosing = ref(false) // picking from the company's 文档
const fileUrl = (f) => chats.value.file(f)
const isImage = (f) => (f.mime ?? f.type).startsWith('image/')

function attach(list) {
  let total = attached.value.reduce((n, f) => n + f.size, 0)
  for (const file of list) {
    const type = IMAGE_TYPES.includes(file.type) ? file.type : docMime(file)
    const name = file.name || 'image.png'
    if (!type) {
      toast(t('backend.errors.chat_file_type', { name }), 'err')
      continue
    }
    if (attached.value.some((f) => f.name === name && f.size === file.size)) continue
    if (total + file.size > FILES_MB * 1024 * 1024) {
      toast(t('backend.errors.chat_files_too_large', { mb: FILES_MB }), 'err')
      break
    }
    total += file.size
    attached.value.push({ file, name, type, size: file.size, url: type.startsWith('image/') ? URL.createObjectURL(file) : '' })
  }
  nextTick(() => input.value?.focus())
}

const forget = (files) => files.forEach((f) => f.url && URL.revokeObjectURL(f.url))
function detach(i) {
  forget(attached.value.splice(i, 1))
}

// a screenshot pasted into the box is attached; a copied text (even one that comes with a picture, as from Excel) is pasted
function onPaste(e) {
  const files = [...(e.clipboardData?.files ?? [])]
  if (!files.length || e.clipboardData.getData('text/plain')) return
  e.preventDefault()
  attach(files)
}

// files dropped anywhere on the conversation; dragleave fires on every child, leaving is when the pointer is outside
const dragging = ref(false)
const hasFiles = (e) => [...(e.dataTransfer?.types ?? [])].includes('Files')
const drop = {
  dragenter: (e) => { if (hasFiles(e)) { e.preventDefault(); dragging.value = true } },
  dragover: (e) => { if (hasFiles(e)) e.preventDefault() },
  dragleave: (e) => { if (!e.currentTarget.contains(e.relatedTarget)) dragging.value = false },
  drop: (e) => {
    if (!hasFiles(e)) return
    e.preventDefault()
    dragging.value = false
    attach(e.dataTransfer.files)
  },
}

// the AI the next question goes to: "provider|model"; one no longer offered (signed out, model gone) falls back to the
// settings page's. Without the list (it failed) nothing is sent, so the server takes the settings page's.
const AI_KEY = 'askAi.model'
const choices = ref(null) // GET /api/ai/choices
const aiKey = ref('')
const aiOf = (provider, model) => `${provider}|${model}`
const offered = (k) => choices.value?.providers.some((p) => p.models.some((m) => aiOf(p.provider, m) === k))
const isDefault = (p, m) => p.provider === choices.value.current.provider && m === choices.value.current.model
api.aiChoices().then((c) => {
  choices.value = c
  let saved = ''
  try { saved = localStorage.getItem(AI_KEY) ?? '' } catch { /* storage blocked: the default */ }
  aiKey.value = offered(saved) ? saved : aiOf(c.current.provider, c.current.model)
}).catch(() => {})
watch(aiKey, (k) => { try { localStorage.setItem(AI_KEY, k) } catch { /* storage blocked */ } })
const ai = () => {
  if (!offered(aiKey.value)) return null
  const [provider, ...rest] = aiKey.value.split('|')
  return { provider, model: rest.join('|') }
}

// the AI writes Markdown; renderGuide escapes every piece of text, links open in a new tab
const html = (text) => renderGuide(text, { link: (href) => ({ href, external: true }), image: () => null, alert: (type) => type }).html

function when(iso) {
  const d = new Date(iso)
  const now = new Date()
  const pad = (n) => String(n).padStart(2, '0')
  if (d.toDateString() === now.toDateString()) return `${pad(d.getHours())}:${pad(d.getMinutes())}`
  return d.getFullYear() === now.getFullYear() ? `${d.getMonth() + 1}/${d.getDate()}` : `${d.getFullYear()}/${d.getMonth() + 1}/${d.getDate()}`
}

async function scrollDown() {
  await nextTick()
  if (list.value) list.value.scrollTop = list.value.scrollHeight
}

let alive = true
let timer = null
onBeforeUnmount(() => {
  alive = false
  clearTimeout(timer)
})

async function loadThreads() {
  try {
    threads.value = await chats.value.list()
  } catch (e) {
    toast(e.message, 'err')
  }
}

// shows a conversation (null: a new one) and puts it in the address
async function open(id) {
  clearTimeout(timer)
  activeId.value = id
  serverRunning.value = false
  messages.value = []
  if (String(route.query.c ?? '') !== String(id ?? '')) router.replace({ query: { ...route.query, c: id ?? undefined } })
  if (id == null) {
    nextTick(() => input.value?.focus())
    return
  }
  loading.value = true
  await refresh(id)
  loading.value = false
}

async function refresh(id) {
  clearTimeout(timer)
  try {
    const view = await chats.value.get(id)
    if (!alive || activeId.value !== id) return
    messages.value = view.messages
    threads.value = view.threads
    serverRunning.value = view.running && !(id in pending)
    if (serverRunning.value) timer = setTimeout(() => refresh(id), POLL_MS)
    scrollDown()
  } catch (e) {
    toast(e.message, 'err')
    if (e.status === 404) open(null)
  }
}

watch(() => props.offer?.id, async () => {
  await loadThreads()
  // the conversation in the address, else the latest one (threads come latest first); none yet: a new one
  const wanted = Number(route.query.c)
  open(threads.value.some((th) => th.id === wanted) ? wanted : (threads.value[0]?.id ?? null))
}, { immediate: true })

async function ask(text = draft.value) {
  const question = text.trim()
  const files = attached.value
  if ((!question && !files.length) || busy.value) return
  const from = activeId.value
  pending[key(from)] = question
  pendingFiles[key(from)] = files
  draft.value = ''
  attached.value = []
  fit()
  scrollDown()
  try {
    const attachments = await Promise.all(files.map(async (f) => ({ name: f.name, type: f.type, data: await base64(f.file) })))
    const view = await chats.value.ask(question, from, attachments, ai())
    forget(files) // the stored ones show from now on
    if (!alive) return
    threads.value = view.threads
    // still looking at the conversation the question was asked in: show the answer (a new one now has its id)
    if (activeId.value === from) {
      delete pending[key(from)]
      delete pendingFiles[key(from)]
      activeId.value = view.thread_id
      messages.value = view.messages
      if (from == null) router.replace({ query: { ...route.query, c: view.thread_id } })
      scrollDown()
    }
  } catch (e) {
    if (!alive) return
    toast(e.message, 'err')
    // the question was not kept: it is back in the box with its files
    if (activeId.value === from && !draft.value && !attached.value.length) {
      draft.value = question
      attached.value = files
    } else {
      forget(files)
    }
  } finally {
    delete pending[key(from)]
    delete pendingFiles[key(from)]
    nextTick(() => {
      fit()
      input.value?.focus()
    })
  }
}

function onKey(e) {
  if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) {
    e.preventDefault()
    ask()
  }
}

// the box grows with its text, up to a limit
function fit() {
  const el = input.value
  if (!el) return
  el.style.height = 'auto'
  el.style.height = `${Math.min(el.scrollHeight, 200)}px`
}

async function remove(th) {
  if (!(await confirmDialog(t('offerDetail.ask.deleteConfirm', { title: th.title }), { title: t('offerDetail.ask.delete'), okText: t('common.delete'), danger: true }))) return
  try {
    threads.value = await chats.value.remove(th.id)
    if (activeId.value === th.id) open(null)
  } catch (e) {
    toast(e.message, 'err')
  }
}

// 加入要问的事: the items of an answer, or of the part of it selected on the page
const picking = ref(null) // { items, fromSelection }; null = dialog closed
function addToAsk(m, e) {
  const md = e.currentTarget.closest('.answer').querySelector('.md')
  const sel = window.getSelection()
  const selected = sel && !sel.isCollapsed && md.contains(sel.anchorNode) && md.contains(sel.focusNode) ? sel.toString() : ''
  const items = askItems(selected || m.content)
  if (!items.length) return toast(t('offerDetail.ask.noItems'))
  picking.value = { items, fromSelection: !!selected }
}
function added(created) {
  const questions = [...(props.offer.questions ?? []), ...created]
  emit('update:offer', { ...props.offer, questions, question_count: questions.length })
}

async function copy(text) {
  try {
    await navigator.clipboard.writeText(text)
    toast(t('offerDetail.ask.copied'))
  } catch (e) {
    toast(e.message, 'err')
  }
}
</script>

<template>
  <div class="card ask">
    <aside class="side">
      <button class="btn new" type="button" :class="{ on: activeId == null }" @click="open(null)">
        <span aria-hidden="true">＋</span> {{ $t('offerDetail.ask.new') }}
      </button>
      <div class="side-label muted">{{ $t('offerDetail.ask.history') }}</div>
      <p v-if="!threads.length && pending.new === undefined" class="muted none">{{ $t('offerDetail.ask.noHistory') }}</p>
      <nav class="threads">
        <!-- a new conversation is saved with its answer; till then its question stands here -->
        <div
          v-if="pending.new !== undefined" class="item" :class="{ on: activeId == null }" role="button" tabindex="0"
          :title="pendingTitle('new')" @click="open(null)" @keydown.enter="open(null)"
        >
          <span class="spin sm" :title="$t('offerDetail.ask.thinking')" />
          <span class="item-title">{{ pendingTitle('new') }}</span>
        </div>
        <div
          v-for="th in threads" :key="th.id" class="item" :class="{ on: th.id === activeId }" role="button" tabindex="0"
          :title="th.title" @click="open(th.id)" @keydown.enter="open(th.id)"
        >
          <span v-if="running(th)" class="spin sm" :title="$t('offerDetail.ask.thinking')" />
          <span class="item-title">{{ th.title }}</span>
          <span class="item-time muted num">{{ when(th.updated_at) }}</span>
          <button class="del" type="button" :title="$t('offerDetail.ask.delete')" :aria-label="$t('offerDetail.ask.delete')" @click.stop="remove(th)">✕</button>
        </div>
      </nav>
    </aside>

    <section class="main" v-on="drop">
      <div v-if="dragging" class="dropzone">{{ $t('offerDetail.ask.dropHint') }}</div>
      <div ref="list" class="thread">
        <div v-if="activeId == null && waiting === null" class="welcome">
          <span class="avatar big" aria-hidden="true">✦</span>
          <h3>{{ $t('offerDetail.ask.title') }}</h3>
          <p class="muted">{{ offer ? $t('offerDetail.ask.welcome', { company: offer.company }) : $t('ask.welcome') }}</p>
          <div class="chips">
            <button v-for="k in suggestions" :key="k" class="chip" type="button" @click="ask(suggestion(k))">
              {{ suggestion(k) }}
            </button>
          </div>
        </div>

        <div v-else class="column">
          <div v-if="loading" class="muted small">…</div>
          <template v-for="m in messages" :key="m.id">
            <div v-if="m.role === 'user'" class="msg me">
              <div class="mine">
                <div v-if="m.files?.length" class="sent-files">
                  <template v-for="f in m.files" :key="f.id">
                    <a v-if="isImage(f)" class="thumb" :href="fileUrl(f)" target="_blank" rel="noopener" :title="f.name">
                      <img :src="fileUrl(f)" :alt="f.name" loading="lazy" />
                    </a>
                    <a v-else class="doc" :href="fileUrl(f)" target="_blank" rel="noopener" :title="f.name">
                      <span aria-hidden="true">📄</span><span class="doc-name">{{ f.name }}</span><span class="muted num">{{ fileSize(f.size) }}</span>
                    </a>
                  </template>
                </div>
                <div v-if="m.content" class="bubble">{{ m.content }}</div>
              </div>
            </div>
            <div v-else class="msg ai">
              <span class="avatar" aria-hidden="true">✦</span>
              <div class="answer">
                <!-- eslint-disable-next-line vue/no-v-html -- renderGuide escapes all text -->
                <div class="md" v-html="html(m.content)" />
                <div class="meta muted">
                  <span>{{ m.model }} · {{ formatFullTime(m.created_at) }}</span>
                  <button class="link" type="button" @click="copy(m.content)">{{ $t('offerDetail.ask.copy') }}</button>
                  <button v-if="offer" class="link" type="button" :title="$t('offerDetail.ask.addToAskTip')" @click="addToAsk(m, $event)">
                    + {{ $t('offerDetail.ask.addToAsk') }}
                  </button>
                </div>
              </div>
            </div>
          </template>
          <div v-if="waiting !== null" class="msg me">
            <div class="mine">
              <div v-if="pendingFiles[key(activeId)]?.length" class="sent-files">
                <template v-for="f in pendingFiles[key(activeId)]" :key="f.name + f.size">
                  <span v-if="f.url" class="thumb"><img :src="f.url" :alt="f.name" /></span>
                  <span v-else class="doc"><span aria-hidden="true">📄</span><span class="doc-name">{{ f.name }}</span><span class="muted num">{{ fileSize(f.size) }}</span></span>
                </template>
              </div>
              <div v-if="waiting" class="bubble">{{ waiting }}</div>
            </div>
          </div>
          <div v-if="busy" class="msg ai">
            <span class="avatar" aria-hidden="true">✦</span>
            <div class="answer thinking"><span class="spin" aria-hidden="true" />{{ $t('offerDetail.ask.thinking') }}</div>
          </div>
        </div>
      </div>

      <form class="composer" @submit.prevent="ask()">
        <div class="box">
          <div v-if="attached.length" class="atts">
            <div v-for="(f, i) in attached" :key="f.name + f.size" class="att" :title="f.name">
              <img v-if="f.url" :src="f.url" alt="" />
              <span v-else class="att-icon" aria-hidden="true">📄</span>
              <span class="att-name">{{ f.name }}</span>
              <button type="button" class="att-x" :title="$t('offerDetail.ask.removeFile')" :aria-label="$t('offerDetail.ask.removeFile')" @click="detach(i)">✕</button>
            </div>
          </div>
          <div class="row">
            <AttachButton compact :accept="ACCEPT" @files="attach" @company="choosing = true" />
            <textarea
              ref="input" v-model="draft" rows="1" maxlength="4000" :placeholder="$t('offerDetail.ask.placeholder')"
              @keydown="onKey" @input="fit" @paste="onPaste"
            />
            <select
              v-if="choices?.providers.length" v-model="aiKey" class="model" :title="$t('offerDetail.ask.model')"
              :aria-label="$t('offerDetail.ask.model')"
            >
              <optgroup v-for="p in choices.providers" :key="p.provider" :label="p.name">
                <option v-for="m in p.models" :key="m" :value="aiOf(p.provider, m)">
                  {{ m }}{{ isDefault(p, m) ? ` ${$t('offerDetail.ask.modelDefault')}` : '' }}
                </option>
              </optgroup>
            </select>
            <button
              class="send" :disabled="busy || (!draft.trim() && !attached.length)" :title="$t('offerDetail.ask.send')"
              :aria-label="$t('offerDetail.ask.send')"
            >
              <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M12 19V5" /><path d="M5 12l7-7 7 7" />
              </svg>
            </button>
          </div>
        </div>
      </form>
    </section>

    <OfferFilePicker v-if="choosing" :offer-id="offer?.id ?? null" :files="attached" @pick="attach" @close="choosing = false" />

    <AskToQuestions
      v-if="picking" :offer="offer" :items="picking.items" :from-selection="picking.fromSelection"
      @added="added" @close="picking = null"
    />
  </div>
</template>

<style scoped>
.ask { display: grid; grid-template-columns: 248px minmax(0, 1fr); height: max(480px, calc(100vh - 290px)); overflow: hidden; }
.small { font-size: 12px; }

/* conversations */
.side { display: flex; flex-direction: column; gap: 4px; min-height: 0; padding: 12px 10px; border-right: 1px solid var(--border); background: var(--surface-2); }
.new { justify-content: flex-start; gap: 6px; width: 100%; }
.new.on { border-color: var(--accent); }
.side-label { margin: 12px 8px 4px; font-size: 11px; letter-spacing: .04em; }
.none { margin: 4px 8px; font-size: 12px; }
.threads { display: flex; flex-direction: column; gap: 2px; overflow-y: auto; min-height: 0; }
.item {
  position: relative; display: flex; align-items: center; gap: 8px; padding: 8px 10px; border-radius: var(--radius-sm);
  color: var(--text-2); font-size: 13px; cursor: pointer;
}
.item:hover { background: var(--surface-3); color: var(--text); }
.item.on { background: var(--accent-soft); color: var(--text); }
.item-title { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.item-time { flex: none; font-size: 11px; }
.del { display: none; flex: none; width: 20px; height: 20px; padding: 0; border: 0; border-radius: 4px; background: none; color: var(--muted); font-size: 11px; cursor: pointer; }
.del:hover { color: var(--danger); background: var(--danger-soft); }
.item:hover .item-time { display: none; }
.item:hover .del { display: block; }

/* the open conversation */
.main { position: relative; display: flex; flex-direction: column; min-width: 0; min-height: 0; }
.thread { flex: 1; min-height: 0; overflow-y: auto; padding: 24px 24px 8px; }
.column { display: flex; flex-direction: column; gap: 20px; max-width: 820px; margin: 0 auto; }
.welcome { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 10px; height: 100%; text-align: center; padding: 0 16px; }
.welcome h3 { margin: 4px 0 0; font-size: 18px; }
.welcome p { margin: 0 0 8px; max-width: 560px; font-size: 13px; line-height: 1.7; }
.chips { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px; max-width: 720px; }
.chip {
  padding: 7px 14px; border: 1px solid var(--border-strong); border-radius: 999px; background: var(--surface-2);
  color: var(--text-2); font: 13px var(--font); cursor: pointer;
}
.chip:hover { color: var(--text); border-color: var(--accent); }

.msg { display: flex; gap: 12px; align-items: flex-start; }
.msg.me { justify-content: flex-end; }
.bubble {
  max-width: 80%; padding: 9px 14px; border-radius: 14px; background: var(--surface-3); border: 1px solid var(--border);
  font-size: 14px; line-height: 1.65; white-space: pre-wrap; overflow-wrap: anywhere;
}
.answer { flex: 1; min-width: 0; padding-top: 3px; font-size: 14px; line-height: 1.75; overflow-wrap: anywhere; }
.avatar { flex: none; display: grid; place-items: center; width: 28px; height: 28px; border-radius: 50%; background: var(--accent); color: #fff; font-size: 13px; }
.avatar.big { width: 40px; height: 40px; font-size: 18px; }
.meta { display: flex; gap: 12px; align-items: center; margin-top: 8px; font-size: 11px; }
.link { border: 0; background: none; padding: 0; color: var(--text-2); font: inherit; cursor: pointer; }
.link:hover { color: var(--text); text-decoration: underline; }
.thinking { display: flex; align-items: center; gap: 8px; color: var(--text-2); }
.spin { flex: none; width: 12px; height: 12px; border: 2px solid var(--border-strong); border-top-color: var(--accent); border-radius: 50%; animation: spin .8s linear infinite; }
.spin.sm { width: 10px; height: 10px; }
@keyframes spin { to { transform: rotate(360deg); } }

.md :deep(> :first-child) { margin-top: 0; }
.md :deep(> :last-child) { margin-bottom: 0; }
.md :deep(h1), .md :deep(h2), .md :deep(h3), .md :deep(h4) { margin: 16px 0 6px; font-size: 15px; font-weight: 600; }
.md :deep(p) { margin: 6px 0; }
.md :deep(ul), .md :deep(ol) { margin: 6px 0; padding-left: 22px; }
.md :deep(li) { margin: 3px 0; }
.md :deep(code) { padding: 1px 5px; border-radius: 4px; background: var(--surface-3); font: 12.5px var(--mono); }
.md :deep(pre) { padding: 10px 12px; border-radius: var(--radius-sm); background: var(--bg); overflow-x: auto; white-space: pre-wrap; }
.md :deep(pre code) { padding: 0; background: none; }
.md :deep(blockquote) { margin: 6px 0; padding-left: 12px; border-left: 3px solid var(--border-strong); color: var(--text-2); }
.md :deep(table) { border-collapse: collapse; margin: 8px 0; font-size: 13px; }
.md :deep(th), .md :deep(td) { border: 1px solid var(--border); padding: 4px 10px; text-align: left; }
.md :deep(a) { color: var(--accent); }
.md :deep(hr) { border: 0; border-top: 1px solid var(--border); margin: 12px 0; }

/* the question box, under the conversation */
.composer { padding: 8px 24px 18px; }
.box {
  display: flex; flex-direction: column; gap: 8px; max-width: 820px; margin: 0 auto; padding: 8px;
  border: 1px solid var(--border-strong); border-radius: 14px; background: var(--bg);
}
.box:focus-within { border-color: var(--accent); }
.row { display: flex; align-items: flex-end; gap: 8px; }
.box textarea {
  flex: 1; min-height: 24px; max-height: 200px; padding: 5px 0; border: 0; outline: 0; resize: none; background: none;
  color: var(--text); font: 14px/1.6 var(--font);
}

/* files: waiting in the box, and sent with a question */
.atts { display: flex; flex-wrap: wrap; gap: 6px; }
.att {
  display: flex; align-items: center; gap: 6px; max-width: 220px; height: 40px; padding: 4px 6px 4px 4px;
  border: 1px solid var(--border); border-radius: var(--radius-sm); background: var(--surface-2); font-size: 12px;
}
.att img { width: 32px; height: 32px; object-fit: cover; border-radius: 4px; }
.att-icon { width: 32px; text-align: center; font-size: 18px; }
.att-name { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.att-x { flex: none; width: 18px; height: 18px; padding: 0; border: 0; border-radius: 4px; background: none; color: var(--muted); font-size: 10px; cursor: pointer; }
.att-x:hover { color: var(--danger); background: var(--danger-soft); }
.mine { display: flex; flex-direction: column; align-items: flex-end; gap: 6px; max-width: 80%; }
.mine .bubble { max-width: 100%; }
.sent-files { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 6px; }
.thumb { display: block; border: 1px solid var(--border); border-radius: 10px; overflow: hidden; background: var(--surface-2); }
.thumb img { display: block; max-width: 220px; max-height: 160px; object-fit: cover; }
.doc {
  display: flex; align-items: center; gap: 6px; max-width: 280px; padding: 8px 12px; border: 1px solid var(--border);
  border-radius: 10px; background: var(--surface-2); color: var(--text); font-size: 13px;
}
a.doc:hover { border-color: var(--border-strong); }
.doc-name { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.doc .num { flex: none; font-size: 11px; }
.dropzone {
  position: absolute; inset: 8px; z-index: 5; display: grid; place-items: center; pointer-events: none;
  border: 2px dashed var(--accent); border-radius: 12px; background: color-mix(in srgb, var(--bg) 85%, transparent);
  color: var(--text); font-size: 14px;
}
.model {
  flex: none; max-width: 190px; height: 32px; padding: 0 8px; border: 1px solid transparent; border-radius: 8px;
  background: none; color: var(--text-2); font: 12px var(--font); cursor: pointer; text-overflow: ellipsis;
}
.model:hover, .model:focus { border-color: var(--border-strong); color: var(--text); outline: 0; }
.model option, .model optgroup { background: var(--surface); color: var(--text); }
.send {
  flex: none; display: grid; place-items: center; width: 32px; height: 32px; border: 0; border-radius: 50%;
  background: var(--accent); color: #fff; cursor: pointer;
}
.send:disabled { background: var(--surface-3); color: var(--muted); cursor: default; }

@media (max-width: 760px) {
  .ask { grid-template-columns: 1fr; grid-template-rows: auto minmax(0, 1fr); }
  .side { max-height: 180px; border-right: 0; border-bottom: 1px solid var(--border); }
}
</style>
