import { currentLocale, t, te } from './i18n'
import { siteLabel } from './jaLabels'

// Option labels are getters so they follow the active locale: `.label` reads the current translation.
function option(group, key, extra = {}) {
  return {
    key,
    ...extra,
    get label() {
      return t(`constants.${group}.${key}`)
    },
  }
}

export const STATUSES = [
  option('status', 'reviewing', { color: '#a78bfa' }),
  option('status', 'interviewing', { color: '#f5a524' }),
  option('status', 'onhold', { color: '#38bdf8' }),
  option('status', 'offered', { color: '#34d399' }),
  option('status', 'accepted', { color: '#22c55e' }),
  option('status', 'declined', { color: '#f472b6' }),
  option('status', 'rejected', { color: '#ef4444' }),
  option('status', 'closed', { color: '#5b6472' }),
]
// 'new' (新收到) was merged into reviewing, 'es' (ES提出) and 'casual' (说明会/面谈) into interviewing; kept in the map so old status-change events still get a label
export const STATUS_MAP = Object.fromEntries([...STATUSES, option('status', 'new', { color: '#8b95a7' }), option('status', 'es', { color: '#2dd4bf' }), option('status', 'casual', { color: '#38bdf8' })].map((s) => [s.key, s]))
export const ACTIVE_STATUSES = ['reviewing', 'interviewing', 'onhold', 'offered']
// status only moves forward (mirrors schemas.can_move); accepted / declined / rejected / closed end an open offer
export const STATUS_FLOW = ['reviewing', 'interviewing', 'onhold', 'offered']
export const FINAL_STATUSES = ['accepted', 'declined', 'rejected', 'closed']

/** The status the 下一步 button moves to, or null when the offer is finished. 暂挂 is optional, so 选考中 goes straight to 内定; 内定 moves on to 已接受. */
export function nextStatus(status) {
  if (FINAL_STATUSES.includes(status)) return null
  if (status === 'offered') return 'accepted'
  const next = STATUS_FLOW[STATUS_FLOW.indexOf(status) + 1] ?? null
  return next === 'onhold' ? 'offered' : next
}

/** 选考中 and 暂挂 swap in either direction (the one move that is not forward); null for any other status. */
export function swapStatus(status) {
  return status === 'interviewing' ? 'onhold' : status === 'onhold' ? 'interviewing' : null
}

export const ES_STATUSES = [
  option('esStatus', 'draft', { color: '#8b95a7' }),
  option('esStatus', 'submitted', { color: '#38bdf8' }),
  option('esStatus', 'passed', { color: '#34d399' }),
  option('esStatus', 'failed', { color: '#f472b6' }),
]
export const ES_STATUS_MAP = Object.fromEntries(ES_STATUSES.map((s) => [s.key, s]))
// kinds of 設問 a sheet can hold: section = heading only; choice = pick one; multi = pick several
// 公司性质: how much I want this company; '' = unset
export const INTERESTS = [
  option('interest', 'want', { color: '#f05d6c' }),
  option('interest', 'follow', { color: '#f5a524' }),
  option('interest', 'practice', { color: '#60a5fa' }),
]
export const INTEREST_MAP = Object.fromEntries(INTERESTS.map((s) => [s.key, s]))
export const SOURCES = ['TechOffer', 'OfferBox']
// stored values stay in Chinese (existing rows depend on them); workStyleLabel() translates them for display
export const WORK_STYLES = ['远程', '混合', '现场']
const WORK_STYLE_KEYS = { 远程: 'remote', 混合: 'hybrid', 现场: 'onsite' }
export function workStyleLabel(value) {
  const key = WORK_STYLE_KEYS[value]
  return key ? t(`constants.workStyle.${key}`) : value
}

export const EVENT_TYPES = [
  option('event', 'message'),
  option('event', 'casual'),
  option('event', 'interview'),
  option('event', 'test'),
  option('event', 'offer'),
  option('event', 'note'),
  option('event', 'next'),
  option('event', 'status'),
]
export const EVENT_MAP = Object.fromEntries(EVENT_TYPES.map((e) => [e.key, e]))

// 日程 kinds (mirrors schemas.ScheduleType); the color marks them on the calendar
export const SCHEDULE_TYPES = [
  option('scheduleType', 'interview', { color: '#f5a524' }),
  option('scheduleType', 'casual', { color: '#38bdf8' }),
  option('scheduleType', 'briefing', { color: '#a78bfa' }),
  option('scheduleType', 'test', { color: '#2dd4bf' }),
  option('scheduleType', 'aptitude', { color: '#f472b6' }),
  option('scheduleType', 'internship', { color: '#34d399' }),
  option('scheduleType', 'deadline', { color: '#f05d6c' }),
  option('scheduleType', 'other', { color: '#8b95a7' }),
]
export const SCHEDULE_MAP = Object.fromEntries(SCHEDULE_TYPES.map((s) => [s.key, s]))
// how a 日程 sits in time: start / end times, whole days, or a point it has to be done by
export const SCHEDULE_MODES = ['timed', 'allday', 'due']
// minutes before the start a reminder pops up; null = no reminder
export const REMIND_OPTIONS = [null, 0, 10, 30, 60, 180, 1440, 4320]

export function remindLabel(minutes) {
  if (minutes == null) return t('schedule.remind.none')
  if (minutes === 0) return t('schedule.remind.atStart')
  if (minutes % 1440 === 0) return t('schedule.remind.days', { n: minutes / 1440 }, minutes / 1440)
  if (minutes % 60 === 0) return t('schedule.remind.hours', { n: minutes / 60 })
  return t('schedule.remind.minutes', { n: minutes })
}

/** "10:00–11:00", "10:00", 全天, or with the end date when it falls on another day ("10:00–11/18 11:00", "全天–11/18");
 * a 截止 "截止" */
export function scheduleTime(s) {
  if (s.due) return t('schedule.dueDay')
  const endDay = s.end_at && s.end_at.slice(0, 10) !== s.start_at.slice(0, 10) ? `${s.end_at.slice(5, 10).replace('-', '/')} ` : ''
  if (s.all_day) return endDay ? `${t('schedule.allDay')}–${endDay.trim()}` : t('schedule.allDay')
  const start = s.start_at.slice(11, 16)
  return s.end_at ? `${start}–${endDay}${s.end_at.slice(11, 16)}` : start
}

/** Local Date -> "2026-11-12" (no UTC shift). */
export function isoDate(d) {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`
}

/** Monthly salary in 円 -> "29.0万" (zh / ja) or "¥290K" (en). */
function salaryAmount(yen) {
  return currentLocale() === 'en'
    ? t('constants.salary.k', { n: Math.round(yen / 1000) })
    : t('constants.salary.man', { n: (yen / 10000).toFixed(1) })
}

export function formatSalary(o) {
  const { salary_min: lo, salary_max: hi } = o
  if (lo == null && hi == null) return '—'
  if (lo != null && hi != null) return lo === hi ? salaryAmount(lo) : `${salaryAmount(lo)}–${salaryAmount(hi)}`
  return lo != null ? `${salaryAmount(lo)}〜` : `〜${salaryAmount(hi)}`
}

/** Timeline title: backend events carry a code + params; old rows keep their stored Chinese title. */
export function eventTitle(e) {
  if (!e.title_code) return e.title
  const key = `backend.${e.title_code}`
  if (!te(key)) return e.title
  const params = { ...(e.title_params ?? {}) }
  // from / to / status hold status keys; show their labels
  for (const k of ['from', 'to', 'status']) {
    if (typeof params[k] === 'string' && STATUS_MAP[params[k]]) params[k] = STATUS_MAP[params[k]].label
  }
  // 辞退 reasons are the site's Japanese words; newer events also keep them item by item, so show those translated
  if (Array.isArray(params.reasons)) {
    const sep = currentLocale() === 'en' ? ', ' : '、'
    params.reason = params.reasons.map((r) => siteLabel(r.label) + (r.details?.length ? `（${r.details.map(siteLabel).join(sep)}）` : '')).join(sep)
  }
  return t(key, params)
}

export function formatDate(s) {
  return s ? s.slice(0, 10) : '—'
}

/** ISO timestamp -> 2026-11-12 18:03:21 */
export function formatFullTime(s) {
  return s ? s.replace('T', ' ').slice(0, 19) : '—'
}

export function formatDateTime(s) {
  if (!s) return '—'
  const [d, time = ''] = s.split('T')
  return time && !time.startsWith('00:00') ? `${d} ${time.slice(0, 5)}` : d
}

/** Days from today until an ISO date (negative = past). */
export function daysUntil(s) {
  if (!s) return null
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return Math.round((new Date(s.slice(0, 10) + 'T00:00:00') - today) / 86400000)
}

export function localNow() {
  const d = new Date()
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset())
  return d.toISOString().slice(0, 16)
}

// research model id -> the AI it runs on (the settings page picks one of these), for texts like "sent to {provider}"
export function aiProviderName(model) {
  if (!model) return 'AI'
  if (model.startsWith('deepseek')) return 'DeepSeek'
  if (model.startsWith('gemini')) return 'Gemini'
  if (/qwen/i.test(model)) return 'Qwen'
  return 'ChatGPT'
}

// background-check total (0-100) → color; thresholds match the backend grades
export function scoreColor(score) {
  if (score == null) return 'var(--muted)'
  return score >= 80 ? 'var(--ok)' : score >= 65 ? 'var(--accent)' : score >= 50 ? 'var(--warn)' : 'var(--danger)'
}
