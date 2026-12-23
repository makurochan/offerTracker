import { currentLocale, t, te } from './i18n'
import { STATUS_MAP } from './constants'

// The backend sends codes, not prose: {code, params} for errors, and validator messages are codes too.
// Text comes from messages/backend/*.js, so errors show in the active locale.
export function codeMessage(code, params = {}) {
  if (!te(`backend.${code}`)) return code
  // params that hold a status key (e.g. errors.status_backward) show the status label
  const shown = { ...params }
  for (const k of ['from', 'to', 'status']) if (STATUS_MAP[shown[k]]) shown[k] = STATUS_MAP[shown[k]].label
  return t(`backend.${code}`, shown)
}

function errorMessage(res, data) {
  const { detail } = data
  if (detail && typeof detail === 'object' && detail.code) return codeMessage(detail.code, detail.params)
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail
      .map((d) => {
        const code = d.msg.replace(/^Value error, /, '')
        // FastAPI's own messages (e.g. "String should have at least 1 character") have no code: name the field instead
        return te(`backend.${code}`) ? codeMessage(code) : t('backend.errors.invalid_field', { field: String(d.loc?.at(-1) ?? '') })
      })
      .join('；')
  }
  return `${res.status} ${res.statusText}`
}

async function request(method, url, body, { keepalive = false } = {}) {
  const headers = { 'Accept-Language': currentLocale() }
  // a File / Blob is sent as is (image upload), anything else as JSON
  const raw = body instanceof Blob
  if (body) headers['Content-Type'] = raw ? body.type : 'application/json'
  const res = await fetch('/api' + url, {
    method,
    headers,
    body: body ? (raw ? body : JSON.stringify(body)) : undefined,
    keepalive, // lets the last auto-save finish while the tab is closing
  })
  if (!res.ok) {
    const text = await res.text().catch(() => '')
    let msg = `${res.status} ${res.statusText}`
    try {
      msg = errorMessage(res, JSON.parse(text))
    } catch {}
    const err = new Error(msg)
    err.status = res.status
    if (backendUnreachable(res, text)) {
      err.message = t('common.backendUnreachable')
      err.unreachable = true
    }
    throw err
  }
  return res.status === 204 ? null : res.json()
}

// The dev server's /api proxy answers 502 (older Vite: 500) with an empty body when the backend is not running or still
// starting up; the backend's own errors always have a body.
function backendUnreachable(res, text) {
  return [500, 502, 503, 504].includes(res.status) && !text.trim()
}

// a file the server sends back (not JSON): the Blob, or the error as request() gives it
async function download(url) {
  const res = await fetch('/api' + url, { headers: { 'Accept-Language': currentLocale() } })
  if (!res.ok) {
    const text = await res.text().catch(() => '')
    let msg = `${res.status} ${res.statusText}`
    try {
      msg = errorMessage(res, JSON.parse(text))
    } catch {}
    throw new Error(backendUnreachable(res, text) ? t('common.backendUnreachable') : msg)
  }
  return res.blob()
}

// a file upload through XHR, since fetch cannot tell how far the upload is: onProgress(loaded, total) while it is sent
function uploadFile(url, file, onProgress) {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest()
    xhr.open('POST', '/api' + url)
    xhr.setRequestHeader('Accept-Language', currentLocale())
    xhr.setRequestHeader('Content-Type', file.type || 'application/octet-stream')
    if (onProgress) xhr.upload.onprogress = (e) => onProgress(e.loaded, e.lengthComputable ? e.total : file.size)
    xhr.onload = () => {
      let data = null
      try {
        data = xhr.responseText ? JSON.parse(xhr.responseText) : null
      } catch {}
      if (xhr.status >= 200 && xhr.status < 300) return resolve(data)
      const res = { status: xhr.status, statusText: xhr.statusText }
      const err = new Error(data ? errorMessage(res, data) : `${xhr.status} ${xhr.statusText}`)
      err.status = xhr.status
      reject(err)
    }
    xhr.onerror = () => reject(new Error(t('offerDetail.images.networkError')))
    xhr.send(file)
  })
}

function query(params = {}) {
  const clean = Object.fromEntries(Object.entries(params).filter(([, v]) => v !== '' && v != null))
  const qs = new URLSearchParams(clean).toString()
  return qs ? `?${qs}` : ''
}

export const api = {
  listOffers: (params) => request('GET', '/offers' + query(params)),
  getOffer: (id) => request('GET', `/offers/${id}`),
  createOffer: (data) => request('POST', '/offers', data),
  updateOffer: (id, data) => request('PATCH', `/offers/${id}`, data),
  deleteOffer: (id) => request('DELETE', `/offers/${id}`),
  deleteEvent: (id) => request('DELETE', `/events/${id}`),
  updateMessage: (id, data) => request('PATCH', `/messages/${id}`, data),
  readMessages: (offerId) => request('POST', `/offers/${offerId}/messages/read`), // marks every unread message of a company as read
  getAnalysis: (offerId) => request('GET', `/offers/${offerId}/analysis`), // the saved AI 分析 of the messages and mails ({summary, actions, waiting, ...}), or null
  analyzeOffer: (offerId, full = false) => request('POST', `/offers/${offerId}/analyze${full ? '?full=1' : ''}`), // AI reads the messages and mails not analyzed yet (all of them with full) and updates the saved analysis
  analyzeAllStatus: () => request('GET', '/analyze/all'), // the global run: {state, total, done, updated, failed, running, done_ids, pending, ...}
  confirmAction: (offerId, actionId) => request('POST', `/offers/${offerId}/analysis/actions/${actionId}/confirm`), // 已确认 of one to-do: returns the analysis
  // 已确认 of one 等对方 line, ignored: its 忽略 (confirmed false takes either back): returns the analysis
  confirmWaiting: (offerId, text, confirmed = true, ignored = false) => request('POST', `/offers/${offerId}/analysis/waiting/confirm`, { text, confirmed, ignored }),
  unconfirmAction: (offerId, actionId) => request('DELETE', `/offers/${offerId}/analysis/actions/${actionId}/confirm`), // takes it back (an ignored one too)
  ignoreAction: (offerId, actionId) => request('POST', `/offers/${offerId}/analysis/actions/${actionId}/ignore`), // 忽略 of one to-do: returns the analysis
  scheduleAction: (offerId, actionId, body) => request('POST', `/offers/${offerId}/analysis/actions/${actionId}/schedule`, body), // a to-do with a date goes into the company's 日程 (body = the 日程 as checked): returns the analysis
  addAnalysisSchedule: (offerId, sid, body) => request('POST', `/offers/${offerId}/analysis/schedules/${sid}/add`, body), // a 日程 the AI found goes into the company's 日程 (body = as checked): returns the analysis
  ignoreAnalysisSchedule: (offerId, sid) => request('POST', `/offers/${offerId}/analysis/schedules/${sid}/ignore`),
  restoreAnalysisSchedule: (offerId, sid) => request('DELETE', `/offers/${offerId}/analysis/schedules/${sid}/ignore`), // takes the ignoring back
  doneAnalysisSchedule: (offerId, sid) => request('POST', `/offers/${offerId}/analysis/schedules/${sid}/done`), // 已完成 (one on the 日程 tab is ticked there too)
  undoneAnalysisSchedule: (offerId, sid) => request('DELETE', `/offers/${offerId}/analysis/schedules/${sid}/done`), // takes it back
  restoreResolved: (offerId, itemId) => request('POST', `/offers/${offerId}/analysis/resolved/${itemId}/restore`), // a to-do the AI resolved by mistake goes back to the list: returns the analysis
  applyMypage: (offerId, fields) => request('POST', `/offers/${offerId}/analysis/mypage/apply`, { fields }), // the マイページ login the AI found (fields: url / account / password, null = all) goes into the 会社マイページ card: returns the analysis
  uploadImage: (offerId, file, groupId, onProgress) =>
    uploadFile(`/offers/${offerId}/images` + query({ name: file.name, group_id: groupId }), file, onProgress),
  moveImage: (id, groupId) => request('PATCH', `/images/${id}`, { group_id: groupId }),
  deleteImage: (id) => request('DELETE', `/images/${id}`),
  imageUrl: (id) => `/api/images/${id}`,
  listImages: (offerId) => request('GET', `/offers/${offerId}/images`), // only the 图片 / 视频 / 文件 of a company: {image_groups, images}
  imageBlob: (id) => download(`/images/${id}`), // the file itself, to attach it to a mail
  openImage: (id) => request('POST', `/images/${id}/open`), // a document opens with this computer's program (only from this computer)
  saveImageContent: (id, blob) => request('PUT', `/images/${id}/content`, blob), // a .docx / .xlsx edited on the page -> the offer
  // 视频分析 of a video / audio file: {transcript, result, error, ..., job: the run under way or null}
  getMediaAnalysis: (id) => request('GET', `/images/${id}/analysis`),
  analyzeMedia: (id, full = false) => request('POST', `/images/${id}/analyze${full ? '?full=1' : ''}`), // runs in the background: poll getMediaAnalysis
  stopMediaAnalysis: (id) => request('DELETE', `/images/${id}/analyze`),
  reviewMedia: (id, full = false) => request('POST', `/images/${id}/review${full ? '?full=1' : ''}`), // 面试评分 of a video / audio: runs like analyzeMedia (poll getMediaAnalysis, stop with stopMediaAnalysis)
  // 人物像分析 of the 適性検査 screenshots of a group (groupId 0 = 未分组): {answers, result, error, images, job}; runs in the background
  getPersona: (offerId, groupId) => request('GET', `/offers/${offerId}/personas/${groupId ?? 0}`),
  analyzePersona: (offerId, groupId) => request('POST', `/offers/${offerId}/personas/${groupId ?? 0}`),
  stopPersona: (offerId, groupId) => request('DELETE', `/offers/${offerId}/personas/${groupId ?? 0}/run`),
  createImageGroup: (offerId, name) => request('POST', `/offers/${offerId}/image-groups`, { name }),
  renameImageGroup: (id, name) => request('PATCH', `/image-groups/${id}`, { name }),
  deleteImageGroup: (id) => request('DELETE', `/image-groups/${id}`),
  // 询问 AI of an offer: its conversations [{id, title, updated_at, count, running}], latest first; one conversation is
  // {thread_id, messages: [{id, role, content, model, created_at}], running, threads}. Asking waits for the answer;
  // threadId null starts a new conversation
  listOfferChats: (offerId) => request('GET', `/offers/${offerId}/chats`),
  getOfferChat: (offerId, threadId) => request('GET', `/offers/${offerId}/chats/${threadId}`),
  // attachments: [{name, type, data (base64)}]; ai: {provider, model} picked next to the question box (aiChoices), null = the settings page's
  askOfferChat: (offerId, text, threadId = null, attachments = [], ai = null) =>
    request('POST', `/offers/${offerId}/chats`, { text, thread_id: threadId, attachments, ...ai }),
  deleteOfferChat: (offerId, threadId) => request('DELETE', `/offers/${offerId}/chats/${threadId}`), // -> the conversations left
  // 询问 AI page: the same about the whole job hunt (global_chat.py)
  listChats: () => request('GET', '/chats'),
  getChat: (threadId) => request('GET', `/chats/${threadId}`),
  askChat: (text, threadId = null, attachments = [], ai = null) => request('POST', '/chats', { text, thread_id: threadId, attachments, ...ai }),
  deleteChat: (threadId) => request('DELETE', `/chats/${threadId}`),
  stats: () => request('GET', '/stats'),
  listSchedules: (start, end) => request('GET', '/schedules' + query({ start, end })),
  upcomingSchedules: (days) => request('GET', '/schedules/upcoming' + query({ days })),
  createSchedule: (offerId, data) => request('POST', `/offers/${offerId}/schedules`, data),
  updateSchedule: (id, data) => request('PATCH', `/schedules/${id}`, data),
  deleteSchedule: (id) => request('DELETE', `/schedules/${id}`),
  markUnavailable: (dates, note) => request('PUT', '/unavailable-days', { dates, note }), // 不能参加的日子; note undefined = keep each day's own
  unmarkUnavailable: (dates) => request('POST', '/unavailable-days/remove', { dates }),
  // 其他资料 of the entry sheet page (images / videos / documents for every company): upload answers with the list, delete with nothing
  listEsFiles: () => request('GET', '/es-files'),
  uploadEsFile: (file, onProgress) => uploadFile('/es-files' + query({ name: file.name }), file, onProgress),
  deleteEsFile: (id) => request('DELETE', `/es-files/${id}`),
  esFileUrl: (id) => `/api/es-files/${id}`,
  openEsFile: (id) => request('POST', `/es-files/${id}/open`),
  saveEsFileContent: (id, blob) => request('PUT', `/es-files/${id}/content`, blob), // a .docx / .xlsx edited on the page -> the list
  getEsFileAnalysis: (id) => request('GET', `/es-files/${id}/analysis`), // the same AI 分析 as getMediaAnalysis
  analyzeEsFile: (id, full = false) => request('POST', `/es-files/${id}/analyze${full ? '?full=1' : ''}`),
  stopEsFileAnalysis: (id) => request('DELETE', `/es-files/${id}/analyze`),
  reviewEsFile: (id, full = false) => request('POST', `/es-files/${id}/review${full ? '?full=1' : ''}`),
  listEntrySheets: () => request('GET', '/entry-sheets'),
  getEntrySheet: (id) => request('GET', `/entry-sheets/${id}`),
  createEntrySheet: (data) => request('POST', '/entry-sheets', data),
  createEsVersion: (sheetId, data) => request('POST', `/entry-sheets/${sheetId}/versions`, data),
  updateEsVersion: (sheetId, id, data) => request('PATCH', `/entry-sheets/${sheetId}/versions/${id}`, data),
  deleteEsVersion: (sheetId, id) => request('DELETE', `/entry-sheets/${sheetId}/versions/${id}`),
  saveEsAnswer: (sheetId, versionId, questionId, text, keepalive = false) =>
    request('PUT', `/entry-sheets/${sheetId}/versions/${versionId}/answers/${questionId}`, { text }, { keepalive }),
  generateEsAnswer: (sheetId, versionId, questionId, data) =>
    request('POST', `/entry-sheets/${sheetId}/versions/${versionId}/answers/${questionId}/generate`, data),
  createEsCard: (sheetId, name, kind = 'education', versionId = null) =>
    request('POST', `/entry-sheets/${sheetId}/cards`, { name, kind, version_id: versionId }),
  renameEsCard: (sheetId, id, name) => request('PATCH', `/entry-sheets/${sheetId}/cards/${id}`, { name }),
  deleteEsCard: (sheetId, id) => request('DELETE', `/entry-sheets/${sheetId}/cards/${id}`),
  // the points of one card ('' = its plain 本文)
  createEsField: (sheetId, cardId, question = '') => request('POST', `/entry-sheets/${sheetId}/cards/${cardId}/fields`, { question }),
  renameEsField: (sheetId, cardId, id, question) => request('PATCH', `/entry-sheets/${sheetId}/cards/${cardId}/fields/${id}`, { question }),
  deleteEsField: (sheetId, cardId, id) => request('DELETE', `/entry-sheets/${sheetId}/cards/${cardId}/fields/${id}`),
  orderEsCards: (sheetId, ids) => request('PUT', `/entry-sheets/${sheetId}/cards/order`, { ids }),
  researchMeta: () => request('GET', '/research/meta'),
  aiModels: () => request('GET', '/ai/models'), // models of the AI provider chosen on the settings page
  // what 询问 AI can be asked with: {current: {provider, model}, providers: [{provider, name, models, error}]} (signed-in ones)
  aiChoices: () => request('GET', '/ai/choices'),
  aiStatus: () => request('GET', '/ai'), // {chatgpt, gemini}: account logins
  aiTest: () => request('POST', '/ai/test'), // one chat call + one web search with the chosen AI and model
  aiLogin: (provider) => request('POST', `/ai/${provider}/login`), // -> {url} of the login page
  aiLogout: (provider) => request('DELETE', `/ai/${provider}`),
  aiQwen: (form) => request('PUT', '/ai/qwen', form), // {base_url, api_key, search_key} of the user's own Qwen server -> status
  getResearch: (id) => request('GET', `/offers/${id}/research`),
  runResearch: (id) => request('POST', `/offers/${id}/research`),
  clearResearch: (id) => request('DELETE', `/offers/${id}/research`),
  researchStatus: (id, known = []) => request('GET', `/offers/${id}/research/status` + query({ known: known.join(',') })),
  researchLiveCall: (id, callId) => request('GET', `/offers/${id}/research/live/${callId}`),
  researchRuns: (id) => request('GET', `/offers/${id}/research/runs`),
  researchRun: (runId) => request('GET', `/research/runs/${runId}`),
  batchResearchStatus: () => request('GET', '/research/batch'),
  enqueueResearch: (id) => request('POST', `/research/batch/${id}`),
  listQuestions: () => request('GET', '/questions'),
  createQuestion: (data) => request('POST', '/questions', data),
  updateQuestion: (id, data) => request('PATCH', `/questions/${id}`, data),
  deleteQuestion: (id) => request('DELETE', `/questions/${id}`),
  addSuggestedQuestions: () => request('POST', '/questions/suggested'),
  generateQuestions: (offerId) => request('POST', `/offers/${offerId}/questions/generate`),
  replyDraft: (offerId, data) => request('POST', `/offers/${offerId}/reply/draft`, data), // AI answer to a mail / message, nothing is sent
  // 询问 AI beside a draft: {kind, ref_id, current, question, history: [{role, content}], action_id} -> {text, model}; nothing is saved
  replyAsk: (offerId, data) => request('POST', `/offers/${offerId}/reply/ask`, data),
  listOutbox: (offerId) => request('GET', `/offers/${offerId}/outbox`),
  createOutbox: (offerId, data) => request('POST', `/offers/${offerId}/outbox`, data), // a confirmed reply: sent at send_at, or now after the 撤销发送 wait (undo_seconds)
  saveDraft: (offerId, data) => request('POST', `/offers/${offerId}/outbox/drafts`, data), // 保存草稿: kept, never sent by itself
  updateDraft: (id, data) => request('PUT', `/outbox/drafts/${id}`, data),
  retryOutbox: (id) => request('POST', `/outbox/${id}/retry`), // a failed reply goes back in the queue, to go out at once
  deleteOutbox: (id) => request('DELETE', `/outbox/${id}`), // cancels a waiting reply / clears a finished one
  unsendOutbox: (id) => request('POST', `/outbox/${id}/unsend`), // 撤销发送 / 取消定时: back to the drafts, unless it started to go out
  sendOutboxNow: (id) => request('POST', `/outbox/${id}/send-now`), // 立即发送: a waiting one goes out now instead of at its time
  // the mail page: its mails need no company (offer_id in data; null = the matcher decides once it is sent)
  listMailOutbox: (view) => request('GET', '/outbox' + query({ view })), // 'drafts' (drafts + failed) | 'scheduled'
  queueMail: (data) => request('POST', '/outbox', data),
  saveMailDraft: (data) => request('POST', '/outbox/drafts', data),
  getSiteAction: (offerId) => request('GET', `/offers/${offerId}/site-action`), // 承認 / 辞退 on the offer's site: reasons + last action
  createSiteAction: (offerId, data) => request('POST', `/offers/${offerId}/site-action`, data), // queued, done by Chrome in the background
  listMail: (params) => request('GET', '/mail' + query(params)),
  getMail: (id) => request('GET', `/mail/${id}`),
  updateMail: (id, data) => request('PATCH', `/mail/${id}`, data), // {offer_id, ignored, read, archived}; read / archived reach Gmail
  deleteMail: (id) => request('DELETE', `/mail/${id}`), // to the Gmail trash, and gone here
  readMail: (params) => request('POST', '/mail/read' + query(params)), // marks the unread mails of a tab (or company) as read
  testMail: () => request('POST', '/mail/test'),
  listExcluded: () => request('GET', '/mail/excluded'),
  addExcluded: (pattern) => request('POST', '/mail/excluded', { pattern }),
  removeExcluded: (pattern) => request('DELETE', '/mail/excluded' + query({ pattern })),
  unexcludeMail: (id) => request('POST', `/mail/${id}/unexclude`),
  mailStyle: () => request('GET', '/mail-style'), // 写信习惯: {running, meta: {learned_at, samples, mails, error}, pending, samples, mails}
  learnMailStyle: () => request('POST', '/mail-style/learn'), // 立即学习 (in the background; the rules land in settings.mail_style)
  mailContacts: () => request('GET', '/mail/contacts'), // [{name, addr, n}] to suggest receivers, the most used first
  // what answering / forwarding a mail starts with, as Gmail does it: {to, cc, subject, quote, reply_all, from, attachments}
  mailCompose: (id, mode) => request('GET', `/mail/${id}/compose` + query({ mode })),
  mailAttachment: (id, index) => download(`/mail/${id}/attachments/${index}`), // a file of a mail, read from Gmail: a Blob
  mailFetchStatus: () => request('GET', '/mail/fetch'),
  mailFetchStart: (mode) => request('POST', '/mail/fetch' + query({ mode })), // 'first' = whole inbox, 'new' = since the last fetch
  mailFetchCancel: () => request('DELETE', '/mail/fetch'),
  getSettings: () => request('GET', '/settings'),
  runBenchmarkResearch: () => request('POST', '/research/benchmark'),
  benchmarkResearchStatus: (known = []) => request('GET', '/research/benchmark/status' + query({ known: known.join(',') })),
  getBenchmarkResearch: () => request('GET', '/research/benchmark'),
  clearBenchmarkResearch: () => request('DELETE', '/research/benchmark'),
  benchmarkResearchRuns: () => request('GET', '/research/benchmark/runs'),
  benchmarkResearchLiveCall: (callId) => request('GET', `/research/benchmark/live/${callId}`),
  saveSettings: (data) => request('PUT', '/settings', data),
  // 系统管理: the installed version, and the update from git (backend/app/system.py)
  systemVersion: () => request('GET', '/system/version'),
  systemAccess: () => request('GET', '/system/access'), // 允许其他设备访问: {allow_remote, addresses}
  checkUpdate: () => request('POST', '/system/check'), // fetches: {behind, ahead, commits, latest, dirty}
  updateSystem: () => request('POST', '/system/update'), // git pull + changed deps: {updated, current, restart, manual_restart, ...}
  restartSystem: () => request('POST', '/system/restart'), // the backend stops and backend/serve.py starts it again
  setup: (data) => request('POST', '/setup', data), // first run: { locale, degree }; the locale is fixed afterwards
  syncStatus: (source) => request('GET', `/sync/${source}`),
  syncStart: (source) => request('POST', `/sync/${source}`),
  syncCancel: (source) => request('DELETE', `/sync/${source}`),
  syncTasks: () => request('GET', '/sync-tasks'),
  createSyncTask: (data) => request('POST', '/sync-tasks', data),
  updateSyncTask: (id, data) => request('PATCH', `/sync-tasks/${id}`, data),
  deleteSyncTask: (id) => request('DELETE', `/sync-tasks/${id}`),
  calendarStatus: () => request('GET', '/calendar'), // {google, icloud}: connection, target calendar, latest sync
  saveGoogleClient: (data) => request('PUT', '/calendar/google/client', data),
  googleAuthUrl: () => request('POST', '/calendar/google/auth'), // {url}: Google's consent page, it returns to this app
  connectICloud: (data) => request('POST', '/calendar/icloud/connect', data),
  listCalendars: (provider) => request('GET', `/calendar/${provider}/calendars`),
  createCalendar: (provider, data) => request('POST', `/calendar/${provider}/calendars`, data), // also becomes the target
  setCalendarTarget: (provider, data) => request('PUT', `/calendar/${provider}/target`, data),
  syncCalendar: (provider) => request('POST', `/calendar/${provider}/sync`),
  setCalendarAutoSync: (provider, enabled) => request('PUT', `/calendar/${provider}/auto`, { enabled }), // 实时同步
  disconnectCalendar: (provider) => request('DELETE', `/calendar/${provider}`),
  slackStatus: () => request('GET', '/slack'), // {connected, hint, mail, messages, schedules, remind, sent_at, error}
  saveSlack: (data) => request('PUT', '/slack', data), // {webhook?} ('' disconnects; a new one is tested) and what is posted
  testSlack: () => request('POST', '/slack/test'),
}
