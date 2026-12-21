<script setup>
import { computed, nextTick, onMounted, ref, watch } from 'vue'
import CompanyLogo from './CompanyLogo.vue'
import StatusBadge from './StatusBadge.vue'

// picks one of offers by typing part of its company name or position (the native <select> lists everything, a full
// line each, and cannot be searched); v-model = the offer id
const model = defineModel({ type: [Number, String], default: '' })
const props = defineProps({
  offers: { type: Array, default: () => [] }, // [{id, company, position, status, logo}], in the order shown
  placeholder: { type: String, default: '' },
  emptyText: { type: String, default: '' }, // nothing matches what was typed
  autofocus: Boolean,
})

const input = ref(null)
const menu = ref(null)
const query = ref('')
const open = ref(false)
const typed = ref(false) // typing narrows the list; opening it fresh shows everything
const active = ref(-1)

const selected = computed(() => props.offers.find((o) => String(o.id) === String(model.value)) ?? null)
// what the box shows while nobody types in it
const syncQuery = () => (query.value = selected.value?.company ?? '')
watch(selected, syncQuery, { immediate: true })

// full-width ＡＤＥＫＡ = adeka, ひらがな = カタカナ, no spaces or ・ー: 「そふとばんく」「softbank」 find ソフトバンク株式会社 / SoftBank
const LEGAL = /株式会社|有限会社|合同会社|[(（]株[)）]/g
function norm(text) {
  return (text || '').normalize('NFKC').toLowerCase()
    .replace(/[ぁ-ゖ]/g, (c) => String.fromCharCode(c.charCodeAt(0) + 0x60))
    .replace(/[\s・･·ー\-_.,、。]/g, '')
}
function subsequence(text, q) {
  let i = 0
  for (const c of text) if (c === q[i] && ++i === q.length) return true
  return false
}

const keyed = computed(() => props.offers.map((o) => ({ o, name: norm(o.company.replace(LEGAL, '')), position: norm(o.position) })))
// best first: the name starts with it, contains it, the position contains it, the name has its letters in order
const items = computed(() => {
  const q = typed.value ? norm(query.value) : ''
  if (!q) return props.offers
  const ranked = []
  for (const { o, name, position } of keyed.value) {
    const rank = name.startsWith(q) ? 0 : name.includes(q) ? 1 : position.includes(q) ? 2 : subsequence(name, q) ? 3 : -1
    if (rank >= 0) ranked.push([rank, o])
  }
  return ranked.sort((a, b) => a[0] - b[0]).map(([, o]) => o) // a stable sort: the given order within a rank
})

function show(all = true) {
  if (all) typed.value = false
  open.value = true
  const i = items.value.findIndex((o) => o === selected.value)
  active.value = typed.value ? (items.value.length ? 0 : -1) : i
  scrollToActive()
}

function onInput() {
  typed.value = true
  show(false)
}

function pick(o) {
  model.value = o.id
  open.value = false
  typed.value = false
  syncQuery()
}

function close() {
  open.value = false
  typed.value = false
  syncQuery() // what was typed without picking is dropped
}

async function scrollToActive() {
  await nextTick()
  menu.value?.children[active.value]?.scrollIntoView({ block: 'nearest' })
}

function onKey(e) {
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
    e.preventDefault()
    if (!open.value) return show()
    const n = items.value.length
    if (!n) return
    const down = e.key === 'ArrowDown'
    active.value = active.value < 0 ? (down ? 0 : n - 1) : (active.value + (down ? 1 : n - 1)) % n
    scrollToActive()
  } else if (e.key === 'Enter') {
    e.preventDefault()
    if (open.value && items.value[active.value]) pick(items.value[active.value])
  } else if (e.key === 'Escape' && open.value) {
    e.stopPropagation() // closes the list, not the dialog
    close()
  }
}

onMounted(() => props.autofocus && input.value?.focus()) // the autofocus attribute is honored once per page, not in a dialog
defineExpose({ focus: () => input.value?.focus() })
</script>

<template>
  <div class="osel">
    <div class="box">
      <CompanyLogo v-if="selected && !typed" :offer="selected" :size="20" class="lead" />
      <span v-else class="lead glass" aria-hidden="true">⌕</span>
      <input
        ref="input" v-model="query" class="input" autocomplete="off" :placeholder="placeholder"
        role="combobox" :aria-expanded="open"
        @focus="$event.target.select()" @click="show()" @input="onInput" @blur="close" @keydown="onKey"
      />
      <span class="caret" :class="{ up: open }" aria-hidden="true">▾</span>
      <ul v-if="open" ref="menu" class="menu" role="listbox">
        <li
          v-for="(o, i) in items" :key="o.id" role="option" :aria-selected="o === selected"
          :class="{ on: i === active, sel: o === selected }" @mousedown.prevent="pick(o)" @mouseenter="active = i"
        >
          <CompanyLogo :offer="o" :size="28" />
          <div class="txt">
            <span class="co">{{ o.company }}</span>
            <span v-if="o.position" class="pos" :title="o.position">{{ o.position }}</span>
          </div>
          <StatusBadge :status="o.status" class="st" />
        </li>
        <li v-if="!items.length" class="empty">{{ emptyText }}</li>
      </ul>
    </div>
    <div v-if="selected?.position" class="pos-hint" :title="selected.position">{{ selected.position }}</div>
  </div>
</template>

<style scoped>
.box { position: relative; display: flex; align-items: center; }
.osel .input { width: 100%; padding-left: 36px; padding-right: 26px; }
.lead { position: absolute; left: 9px; pointer-events: none; }
.glass { width: 20px; text-align: center; color: var(--muted); font-size: 16px; }
.pos-hint { margin-top: 4px; font-size: 12px; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.caret { position: absolute; right: 10px; color: var(--muted); font-size: 12px; pointer-events: none; transition: transform .15s; }
.caret.up { transform: rotate(180deg); }
.menu {
  position: absolute; z-index: 30; left: 0; right: 0; top: calc(100% + 4px); max-height: 320px; overflow-y: auto;
  margin: 0; padding: 4px; list-style: none; background: var(--surface-2); border: 1px solid var(--border-strong);
  border-radius: var(--radius-sm); box-shadow: 0 8px 24px rgba(0, 0, 0, .35);
}
.menu li { display: flex; align-items: center; gap: 10px; padding: 6px 8px; border-radius: 4px; cursor: pointer; }
.menu li.on { background: var(--surface-3); }
.menu li.sel .co { color: var(--accent); }
.txt { display: flex; flex-direction: column; min-width: 0; flex: 1; line-height: 1.35; }
.co { font-size: 13px; color: var(--text); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.pos { font-size: 12px; color: var(--muted); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.st { flex: none; }
.menu li.empty { justify-content: center; padding: 12px; font-size: 13px; color: var(--muted); cursor: default; }
</style>
