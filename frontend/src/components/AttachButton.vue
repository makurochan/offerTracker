<script setup>
import { onBeforeUnmount, ref, watch } from 'vue'

// 添加附件 of a mail being written: a menu of where the files come from — this computer (files: the FileList picked), or
// the company's 文档 tab (company: the caller opens OfferFilePicker). noCompany = the reason the second is off.
// Also used by 询问 AI: compact = only the 📎, accept = the types the file dialog offers; localOnly = there is no company
// (the 询问 AI page), so the button opens the file dialog without the menu
defineProps({
  disabled: { type: Boolean, default: false },
  noCompany: { type: String, default: '' },
  compact: { type: Boolean, default: false },
  accept: { type: String, default: '' },
  localOnly: { type: Boolean, default: false },
})
const emit = defineEmits(['files', 'company'])

const open = ref(false)
const root = ref(null)
const fileEl = ref(null)

// a click anywhere else closes the menu
const away = (e) => root.value && !root.value.contains(e.target) && (open.value = false)
watch(open, (v) => (v ? document.addEventListener('mousedown', away) : document.removeEventListener('mousedown', away)))
onBeforeUnmount(() => document.removeEventListener('mousedown', away))

function local() {
  open.value = false
  fileEl.value.click()
}

function company() {
  open.value = false
  emit('company')
}

const onPick = (e) => {
  emit('files', e.target.files)
  e.target.value = '' // the same file can be picked again after it was removed
}
</script>

<template>
  <div ref="root" class="attach" @keydown.esc.stop="open = false">
    <input ref="fileEl" type="file" multiple hidden :accept="accept || undefined" @change="onPick" />
    <button
      type="button" class="btn ghost" :class="{ compact }" :disabled="disabled" :title="compact ? $t('mail.compose.attach') : undefined"
      :aria-label="compact ? $t('mail.compose.attach') : undefined" @click="localOnly ? local() : (open = !open)"
    >📎<template v-if="!compact"> {{ $t('mail.compose.attach') }} ▾</template></button>
    <div v-if="open" class="menu">
      <button type="button" class="item" @click="local">💻 {{ $t('mail.compose.fromComputer') }}</button>
      <button type="button" class="item" :disabled="!!noCompany" :title="noCompany || $t('mail.compose.fromCompanyHint')" @click="company">
        🗂 {{ $t('mail.compose.fromCompany') }}
      </button>
    </div>
  </div>
</template>

<style scoped>
.attach { position: relative; display: inline-flex; }
.compact { width: 32px; height: 32px; padding: 0; justify-content: center; border-radius: 50%; font-size: 15px; }
.menu {
  position: absolute; left: 0; bottom: calc(100% + 6px); z-index: 10; min-width: 200px; padding: 6px;
  background: var(--surface); border: 1px solid var(--border-strong); border-radius: var(--radius-sm); box-shadow: 0 12px 30px rgba(0, 0, 0, .4);
}
.item {
  display: block; width: 100%; padding: 8px; border: 0; border-radius: 4px; white-space: nowrap;
  background: transparent; color: var(--text); font: 13px var(--font); text-align: left; cursor: pointer;
}
.item:hover:not(:disabled) { background: var(--surface-2); }
.item:disabled { color: var(--muted); cursor: default; }
</style>
