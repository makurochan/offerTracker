import { reactive, ref } from 'vue'
import { api } from './api'
import { t } from './i18n'
import { toast } from './toast'

// The AI 分析 of each company's messages and mails (offerId -> the saved analysis, null when there is none), as the backend
// keeps it. The 消息 and 邮件 tabs show the same one. `analyzing` says which companies have a run going: it outlives the tab,
// and its result lands here all the same.
export const analyses = reactive({})
export const analyzing = reactive({})

// A to-do with a deadline of its own (due) counts down to it; when the company advises an earlier day (advised: "finish by
// 12/25, nothing can be handed in from 12/28 on") it counts down to that day while it is still ahead. One without either has to be
// handled within a time set by its priority, counted from when it first came up (created_at): 紧急 1 day, 一般 2, 不急 3; that one
// is only a guide (soft), and is worded and drawn as such.
export const HANDLE_DAYS = { high: 1, medium: 2, low: 3 }
const HOUR = 3600000
const DAY = 24 * HOUR

// the clock the countdowns read; one timer for the whole page
export const clock = ref(Date.now())
setInterval(() => (clock.value = Date.now()), 60000)

// a date-only time lasts the whole day
const at = (when) => new Date(when.length <= 10 ? `${when}T23:59:59` : when).getTime()

/** What a to-do counts down to: { by (ms), kind: 'advised' | 'due' | 'soft' }, null when it cannot be told. */
function aim(a) {
  const advised = a.advised ? at(a.advised) : NaN
  if (advised > clock.value) return { by: advised, kind: 'advised' }
  if (a.due) return Number.isNaN(at(a.due)) ? null : { by: at(a.due), kind: 'due' }
  if (!Number.isNaN(advised)) return { by: advised, kind: 'due' } // the advised day is all there is, and it is over
  const by = a.created_at ? new Date(a.created_at).getTime() + (HANDLE_DAYS[a.priority] ?? HANDLE_DAYS.medium) * DAY : NaN
  return Number.isNaN(by) ? null : { by, kind: 'soft' }
}

/** When a to-do has to be handled (ms), null when it cannot be told. */
export const handleBy = (a) => aim(a)?.by ?? null

/** "12/12 10:00", or "12/12" for a whole day */
export const shortWhen = (when) => `${when.slice(5, 10).replace('-', '/')}${when.length > 10 ? ` ${when.slice(11, 16)}` : ''}`

function span(ms) {
  const d = Math.floor(ms / DAY)
  const h = Math.floor((ms % DAY) / HOUR)
  if (d) return h ? `${t('analyze.countdown.d', { n: d })}${t('analyze.countdown.h', { n: h })}` : t('analyze.countdown.d', { n: d })
  if (h) return t('analyze.countdown.h', { n: h })
  return t('analyze.countdown.m', { n: Math.max(1, Math.floor(ms / 60000)) })
}

/** The countdown of an open to-do: { text, level: 'over' | 'urgent' (under 12 hours) | 'soon' (under a day) | '', soft (no
 * deadline is known: the time is only a guide) } or null. */
export function countdown(a) {
  const to = aim(a)
  if (to == null) return null
  const left = to.by - clock.value
  const soft = to.kind === 'soft'
  if (left <= 0) return { text: t(soft ? 'analyze.countdown.softOver' : 'analyze.countdown.over', { time: span(-left) }), level: 'over', soft }
  const text = to.kind === 'advised' ? t('analyze.countdown.advised', { date: shortWhen(a.advised), time: span(left) })
    : t(soft ? 'analyze.countdown.soft' : 'analyze.countdown.left', { time: span(left) })
  return { text, level: left < 12 * HOUR ? 'urgent' : left < DAY ? 'soon' : '', soft }
}

/** The 日程 a 加入日程 dialog starts from: a 截止日程 keeps the day only, so the clock time of the deadline goes into its note. */
export function withDueTime(draft, time) {
  if (!draft.due || !time || (draft.note ?? '').includes(time)) return draft
  return { ...draft, note: [t('analyze.dueAt', { time }), draft.note].filter(Boolean).join('\n') }
}

/** What the AI 分析 says about one message or mail (source 'message' | 'mail'): { text (its one-line gist), actions (the to-dos
 * that come from it), schedules (the 日程 found in it, not the ignored ones) }; null when it says nothing about it. */
export function aiOf(offerId, source, id) {
  const a = analyses[offerId]
  if (!a) return null
  const text = a.digests?.[`${source}:${id}`] ?? ''
  const actions = a.actions.filter((x) => x.source === source && x.ref_id === id)
  const schedules = a.schedules.filter((x) => x.source === source && x.ref_id === id && x.state !== 'ignored')
  return text || actions.length || schedules.length ? { text, actions, schedules } : null
}

/** The passages of a message / mail its to-dos and 日程 rest on (aiOf), to mark in its text. */
export const marksOf = (ai) => (ai ? [...ai.actions, ...ai.schedules].filter((x) => x.quote).map((x) => ({ id: x.id, quote: x.quote })) : [])

/** Loads the analysis of a company unless it is loaded already (the 消息 / 邮件 tabs show it on their cards). */
export function ensureAnalysis(offerId) {
  if (!(offerId in analyses)) loadAnalysis(offerId)
}

export async function loadAnalysis(offerId) {
  try {
    const saved = await api.getAnalysis(offerId)
    if (!analyzing[offerId]) analyses[offerId] = saved // a run that is going will bring a newer one
  } catch {
    // what is on screen stays
  }
}

/** Reads what is new (full: everything again) and updates the saved analysis. */
export async function analyzeOffer(offerId, { full = false } = {}) {
  if (analyzing[offerId]) return
  analyzing[offerId] = true
  try {
    analyses[offerId] = await api.analyzeOffer(offerId, full)
  } catch (e) {
    toast(e.message, 'err')
  } finally {
    delete analyzing[offerId]
  }
}

/** A reply went out: the backend reads it into the analysis by itself (outbox.py). This shows that run and brings its result:
 * a call while it is going waits for it (409), one after it finds nothing new and makes no AI call. */
export async function analyzeAfterSend(offerId) {
  if (analyzing[offerId]) return
  analyzing[offerId] = true
  try {
    for (let tries = 0; tries < 150; tries++) {
      try {
        analyses[offerId] = await api.analyzeOffer(offerId, false)
        return
      } catch (e) {
        if (e.status !== 409) throw e
        await new Promise((done) => setTimeout(done, 2000))
      }
    }
  } catch (e) {
    toast(e.message, 'err')
  } finally {
    delete analyzing[offerId]
  }
}

const ACTION_OPS = { confirm: api.confirmAction, ignore: api.ignoreAction, undo: api.unconfirmAction }

/** op 'confirm' (已确认 of one to-do), 'ignore' (忽略: the user will not do it) or 'undo' (takes either back): true when
 * it was saved. */
export async function confirmAction(offerId, actionId, op = 'confirm') {
  try {
    analyses[offerId] = await ACTION_OPS[op](offerId, actionId)
    return true
  } catch (e) {
    toast(e.message, 'err')
    return false
  }
}

/** 恢复: a to-do the AI resolved by mistake goes back to the list: true when it was saved. */
export async function restoreResolved(offerId, itemId) {
  try {
    analyses[offerId] = await api.restoreResolved(offerId, itemId)
    return true
  } catch (e) {
    toast(e.message, 'err')
    return false
  }
}

/** op 'confirm' (已确认 of one 等对方 line), 'ignore' (忽略) or 'undo' (takes either back): true when it was saved. */
export async function confirmWaiting(offerId, text, op = 'confirm') {
  try {
    analyses[offerId] = await api.confirmWaiting(offerId, text, op !== 'undo', op === 'ignore')
    return true
  } catch (e) {
    toast(e.message, 'err')
    return false
  }
}

/** A to-do with a date goes into the company's 日程 (a deadline, or the test / interview itself), as the user checked it
 * (body, see scheduleForm.js schedulePayload): true when it was saved. */
export async function scheduleAction(offerId, actionId, body) {
  try {
    analyses[offerId] = await api.scheduleAction(offerId, actionId, body)
    return true
  } catch (e) {
    toast(e.message, 'err')
    return false
  }
}

/** What to do with a 日程 the AI found: op 'add' (into the company's 日程, as the user checked it: body), 'ignore',
 * 'restore' (takes ignoring back), 'done' (已完成) or 'undone' (takes that back): true when it was saved. */
export async function decideSchedule(offerId, scheduleId, op, body) {
  const call = {
    add: api.addAnalysisSchedule, ignore: api.ignoreAnalysisSchedule, restore: api.restoreAnalysisSchedule,
    done: api.doneAnalysisSchedule, undone: api.undoneAnalysisSchedule,
  }[op]
  try {
    analyses[offerId] = await call(offerId, scheduleId, body)
    return true
  } catch (e) {
    toast(e.message, 'err')
    return false
  }
}

/** 填入: the マイページ login the AI found goes into the company's 会社マイページ card (fields: 'url' / 'account' / 'password',
 * null = all it found): true when it was saved. */
export async function applyMypage(offerId, fields = null) {
  try {
    analyses[offerId] = await api.applyMypage(offerId, fields)
    return true
  } catch (e) {
    toast(e.message, 'err')
    return false
  }
}

// ---- the global 分析: every company's new messages and mails, one after the other, run by the backend ----

// the run as the backend reports it (null until asked): {state, total, done, updated, failed, running, done_ids, pending, ...}
export const globalJob = ref(null)
const POLL_MS = 1500
let poller = null
let watching = false // true while this page started / joined a run, so its end is announced once
let runStart = null
const refreshed = new Set() // companies of the run whose analysis was reloaded already

// a company the run has finished is reloaded when its analysis is on screen (or was loaded before)
function refreshDone(ids = []) {
  for (const id of ids) {
    if (refreshed.has(id)) continue
    refreshed.add(id)
    if (id in analyses) loadAnalysis(id)
  }
}

/** One line on how a finished (or stopped) run went. */
export function jobResult(status) {
  if (!status.total) return t('analyze.all.nothing')
  const failed = status.failed.length
  return t(`analyze.all.${status.state === 'cancelled' ? 'stopped' : 'done'}${failed ? 'Failed' : ''}`, { n: status.updated, failed }, status.updated)
}

function announce(status) {
  toast(jobResult(status), status.failed.length ? 'err' : 'ok', 6000)
}

function follow(status) {
  if (status.started_at !== runStart) {
    runStart = status.started_at
    refreshed.clear()
  }
  globalJob.value = status
  clearTimeout(poller)
  poller = null
  if (status.state === 'running') {
    watching = true
    refreshDone(status.done_ids)
    poller = setTimeout(poll, POLL_MS)
  } else if (watching) {
    watching = false
    refreshDone(status.done_ids)
    announce(status)
  }
}

async function poll() {
  try {
    follow(await api.analyzeAllStatus())
  } catch {
    // the backend restarting or one slow answer must not leave the run shown as running forever: ask again a bit later
    clearTimeout(poller)
    poller = setTimeout(poll, POLL_MS * 4)
  }
}

/** Asks the backend for the run's state (and follows it while it is running). */
export async function loadGlobalJob() {
  try {
    follow(await api.analyzeAllStatus())
  } catch {
    // what is on screen stays
  }
}

// my own mail address: a mail from it is my reply, not something to answer (asked once)
let mine = null

export function myAddresses() {
  mine ??= api
    .getSettings()
    .then((s) => [s.logins?.gmail?.email?.toLowerCase()].filter(Boolean))
    .catch(() => {
      mine = null // try again next time
      return []
    })
  return mine
}
