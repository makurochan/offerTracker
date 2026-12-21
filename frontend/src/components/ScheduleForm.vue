<script setup>
import { onMounted, ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import Modal from './Modal.vue'
import ScheduleFields from './ScheduleFields.vue'
import OfferSelect from './OfferSelect.vue'
import { api } from '../api'
import { toast } from '../toast'
import { confirmDialog } from '../confirm'
import { scheduleError, scheduleFormOf, schedulePayload } from '../scheduleForm'

// schedule = edit it; otherwise a new one for offerId (or an offer picked here) on date (YYYY-MM-DD)
const props = defineProps({
  schedule: { type: Object, default: null },
  offerId: { type: [Number, String], default: null },
  date: { type: String, default: '' },
})
const emit = defineEmits(['close', 'saved', 'deleted'])
const { t } = useI18n()

const s = props.schedule
const form = scheduleFormOf(s, { offerId: props.offerId, date: props.date })
const offers = ref([])
const DEAD_STATUSES = ['declined', 'rejected', 'closed']
const pickOffer = !s && !props.offerId

onMounted(async () => {
  if (!pickOffer) return
  try {
    // offers that are over (已拒绝 / 被拒绝 / 已结束) are left out: their 日程 would not show on the calendar nor remind
    // (backend schedules.py DEAD_STATUSES)
    offers.value = (await api.listOffers({ sort: 'updated' })).filter((o) => !DEAD_STATUSES.includes(o.status))
  } catch (e) {
    toast(e.message, 'err')
  }
})

// ---- autosave: every change is saved shortly after; a new schedule is created on its first change ----
const savedId = ref(s?.id ?? null)
const error = ref('') // why the current input cannot be saved
const status = ref('') // '' | saving | saved
let timer = null
let pending = Promise.resolve()

function check() {
  if (!form.offer_id) return t('schedule.needOffer')
  return scheduleError(form)
}

async function save() {
  timer = null
  error.value = check()
  if (error.value) return
  status.value = 'saving'
  try {
    const saved = savedId.value
      ? await api.updateSchedule(savedId.value, schedulePayload(form))
      : await api.createSchedule(form.offer_id, schedulePayload(form))
    savedId.value = saved.id
    status.value = 'saved'
    emit('saved', saved)
  } catch (e) {
    status.value = ''
    toast(e.message, 'err')
  }
}

watch(form, () => {
  clearTimeout(timer)
  status.value = ''
  timer = setTimeout(() => (pending = pending.then(save)), 600)
})

// closing saves what is still waiting for the timer
async function close() {
  if (timer) {
    clearTimeout(timer)
    pending = pending.then(save)
  }
  await pending
  emit('close')
}

// ---- 完成 / 删除: only once the schedule exists ----
const done = ref(s?.done ?? false)
const busy = ref(false)

async function toggleDone() {
  busy.value = true
  pending = pending.then(async () => {
    try {
      const saved = await api.updateSchedule(savedId.value, { done: !done.value })
      done.value = saved.done
      emit('saved', saved)
    } catch (e) {
      toast(e.message, 'err')
    }
  })
  await pending
  busy.value = false
}

async function remove() {
  const title = form.title.trim() || s?.title || ''
  if (!(await confirmDialog(t('schedule.deleteConfirm', { title }), { title: t('schedule.deleteTitle'), okText: t('common.delete'), danger: true }))) return
  // what is still waiting for the timer would only be thrown away
  clearTimeout(timer)
  timer = null
  busy.value = true
  await pending
  try {
    await api.deleteSchedule(savedId.value)
    toast(t('schedule.deleted'))
    emit('deleted', savedId.value)
    emit('close')
  } catch (e) {
    busy.value = false
    toast(e.message, 'err')
  }
}

</script>

<template>
  <Modal :title="schedule ? $t('schedule.editTitle') : $t('schedule.newTitle')" width="620px" @close="close">
    <form @submit.prevent>
      <div v-if="pickOffer" class="field offer"><span>{{ $t('schedule.label.offer') }}<em>*</em></span>
        <OfferSelect
          v-model="form.offer_id" :offers="offers" autofocus
          :placeholder="$t('schedule.placeholder.offer')" :empty-text="$t('schedule.noOfferMatch')"
        />
      </div>

      <ScheduleFields :form="form" :autofocus="!pickOffer" />
    </form>

    <template #footer>
      <button v-if="savedId" class="btn danger" type="button" :disabled="busy" @click="remove">{{ $t('common.delete') }}</button>
      <span class="status" :class="{ err: error }">
        {{ error || (status === 'saving' ? $t('schedule.saving') : status === 'saved' ? $t('schedule.autoSaved') : '') }}
      </span>
      <button v-if="savedId" class="btn" :class="{ on: done }" type="button" :disabled="busy" @click="toggleDone">
        ✓ {{ done ? $t('schedule.markUndone') : $t('schedule.markDone') }}
      </button>
    </template>
  </Modal>
</template>

<style scoped>
.offer { margin-bottom: 14px; }
.status { flex: 1; align-self: center; min-height: 18px; font-size: 12px; color: var(--muted); text-align: right; }
.status.err { color: var(--danger); }
.btn.on { color: var(--ok); border-color: var(--ok); }
</style>
