<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import Modal from './Modal.vue'
import OfferSelect from './OfferSelect.vue'
import { api } from '../api'
import { docLabel, isDoc } from '../docTypes'
import { ATTACH_LIMIT, fileSize, offerFile } from '../mailFiles'
import { toast } from '../toast'

// Attachments taken from the company's 图片 / 视频 / 文件 tab, grouped as there. A file already attached shows as added, and
// one that would go over Gmail's 25 MB with what is attached and picked cannot be picked. The files picked come back as
// File objects (pick), attached as if they had been picked from disk.
// Without offerId (the 询问 AI page) the company is chosen first, at the top of the dialog
const props = defineProps({
  offerId: { type: Number, default: null },
  files: { type: Array, default: () => [] }, // what the mail has attached already
})
const emit = defineEmits(['pick', 'close'])
const { t } = useI18n()

const data = ref(null) // GET /offers/{id}/images
const picked = ref(new Set())
const reading = ref(false)
const company = ref(props.offerId ?? '') // the company whose files are listed
const offers = ref(null) // the companies to choose from, without offerId

onMounted(async () => {
  if (props.offerId != null) return
  try {
    offers.value = (await api.listOffers()).sort((a, b) => a.company.localeCompare(b.company))
  } catch (e) {
    toast(e.message, 'err')
    emit('close')
  }
})

// another company: its files, the ones picked of the one before are dropped
watch(company, async (id) => {
  data.value = null
  picked.value = new Set()
  if (id === '' || id == null) return
  try {
    const files = await api.listImages(id)
    if (company.value === id) data.value = files
  } catch (e) {
    toast(e.message, 'err')
    if (props.offerId != null) emit('close')
  }
}, { immediate: true })

// 未分组 first, then the groups in creation order, as on the tab; empty ones are left out
const sections = computed(() => {
  if (!data.value) return []
  const { images, image_groups: groups } = data.value
  return [{ id: null, name: t('offerDetail.images.ungrouped') }, ...groups]
    .map((g) => ({ ...g, images: images.filter((i) => (i.group_id ?? null) === g.id) }))
    .filter((g) => g.images.length)
})
const byId = computed(() => new Map((data.value?.images ?? []).map((i) => [i.id, i])))
const attached = (img) => props.files.some((f) => f.name === img.name && f.size === img.size)
const pickedSize = computed(() => [...picked.value].reduce((n, id) => n + (byId.value.get(id)?.size ?? 0), 0))
const room = computed(() => ATTACH_LIMIT - props.files.reduce((n, f) => n + f.size, 0) - pickedSize.value)
const tooBig = (img) => !picked.value.has(img.id) && img.size > room.value
const kind = (img) => (img.mime.startsWith('image/') ? 'image' : img.mime.startsWith('video/') ? 'video' : img.mime.startsWith('audio/') ? 'audio' : 'doc')

function toggle(img) {
  if (attached(img) || tooBig(img) || reading.value) return
  const next = new Set(picked.value)
  if (!next.delete(img.id)) next.add(img.id)
  picked.value = next
}

async function confirm() {
  if (!picked.value.size) return
  reading.value = true
  try {
    emit('pick', await Promise.all([...picked.value].map((id) => offerFile(byId.value.get(id)))))
    emit('close')
  } catch (e) {
    toast(e.message, 'err')
  } finally {
    reading.value = false
  }
}
</script>

<template>
  <Modal :title="$t('mail.compose.picker.title')" width="620px" @close="emit('close')">
    <div v-if="offerId == null" class="company">
      <p v-if="!offers" class="muted">{{ $t('common.loading') }}</p>
      <OfferSelect
        v-else v-model="company" :offers="offers" autofocus
        :placeholder="$t('mail.compose.picker.company')" :empty-text="$t('mail.compose.picker.noCompany')"
      />
    </div>
    <template v-if="company === '' || company == null" />
    <p v-else-if="!data" class="muted">{{ $t('common.loading') }}</p>
    <p v-else-if="!sections.length" class="muted">{{ $t('mail.compose.picker.empty') }}</p>
    <div v-else class="sections">
      <section v-for="s in sections" :key="s.id ?? 'loose'">
        <h3>{{ s.name }} <span class="muted num">{{ s.images.length }}</span></h3>
        <ul class="list">
          <li
            v-for="img in s.images" :key="img.id" class="item"
            :class="{ on: picked.has(img.id) || attached(img), off: attached(img) || tooBig(img) }"
            :title="tooBig(img) ? $t('mail.compose.picker.tooBig') : img.name" @click="toggle(img)"
          >
            <input type="checkbox" :checked="picked.has(img.id) || attached(img)" :disabled="attached(img) || tooBig(img)" tabindex="-1" />
            <span class="icon">
              <img v-if="kind(img) === 'image'" :src="api.imageUrl(img.id)" alt="" loading="lazy" />
              <template v-else-if="kind(img) === 'video'">🎬</template>
              <template v-else-if="kind(img) === 'audio'">♪</template>
              <span v-else-if="isDoc(img.mime)" class="label">{{ docLabel(img) }}</span>
            </span>
            <span class="name">{{ img.name || `#${img.id}` }}</span>
            <span v-if="attached(img)" class="tag">{{ $t('mail.compose.picker.added') }}</span>
            <span v-else-if="tooBig(img)" class="tag warn">{{ $t('mail.compose.picker.over') }}</span>
            <span class="muted num">{{ fileSize(img.size) }}</span>
          </li>
        </ul>
      </section>
    </div>

    <template #footer>
      <span v-if="picked.size" class="muted sum">{{ $t('mail.compose.picker.sum', { n: picked.size, size: fileSize(pickedSize) }, picked.size) }}</span>
      <span class="spacer" />
      <button type="button" class="btn ghost" @click="emit('close')">{{ $t('common.cancel') }}</button>
      <button type="button" class="btn primary" :disabled="!picked.size || reading" @click="confirm">
        {{ reading ? $t('mail.compose.picker.reading') : $t('mail.compose.picker.add') }}
      </button>
    </template>
  </Modal>
</template>

<style scoped>
.company { margin-bottom: 14px; }
.sections { display: flex; flex-direction: column; gap: 14px; }
h3 { margin: 0 0 6px; font-size: 13px; font-weight: 600; color: var(--text-2); }
.list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 4px; }
.item {
  display: flex; align-items: center; gap: 10px; padding: 6px 10px; border: 1px solid var(--border); border-radius: var(--radius-sm);
  cursor: pointer; font-size: 13px;
}
.item:hover:not(.off) { border-color: var(--border-strong); background: var(--surface-2); }
.item.on { border-color: var(--accent); }
.item.off { cursor: default; opacity: .55; }
.item input { margin: 0; flex: none; accent-color: var(--accent); pointer-events: none; }
.icon {
  flex: none; width: 36px; height: 36px; display: flex; align-items: center; justify-content: center; overflow: hidden;
  border-radius: 4px; background: var(--surface-2); font-size: 16px;
}
.icon img { width: 100%; height: 100%; object-fit: cover; }
.label { font-size: 9.5px; font-weight: 700; color: var(--text-2); }
.name { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.tag { flex: none; font-size: 11.5px; color: var(--accent); }
.tag.warn { color: var(--danger); }
.num { flex: none; font-size: 12px; }
.sum { align-self: center; font-size: 12px; }
.spacer { flex: 1; }
</style>
