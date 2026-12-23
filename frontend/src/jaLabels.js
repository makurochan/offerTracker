import labels from './i18n/messages/jaLabels'
import { t } from './i18n'

// Text the backend keeps in Japanese (built-in エントリーシート labels, the sites' approve / decline answers) -> its message
// key, found by the ja value in messages/jaLabels.js. Only the display changes: the backend and the sites keep the Japanese.
const KEYS = new Map()
const CANCEL_KEYS = new Map() // 承認の取り消し: only for siteLabel()
for (const [group, entries] of Object.entries(labels.ja)) {
  for (const [name, text] of Object.entries(entries)) (group === 'cancel' ? CANCEL_KEYS : KEYS).set(text, `jaLabels.${group}.${name}`)
}

/** The text in the interface language; text it does not know (written or renamed by the user) is returned as it is. */
export function jaLabel(text) {
  const key = KEYS.get(text)
  return key ? t(key) : text
}

/** jaLabel() for the answers of the sites' own forms (reasons, details), which are never text the user typed. */
export function siteLabel(text) {
  const key = CANCEL_KEYS.get(text)
  return key ? t(key) : jaLabel(text)
}
