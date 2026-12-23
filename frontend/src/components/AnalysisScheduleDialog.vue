<script setup>
import { computed, ref } from 'vue'
import Modal from './Modal.vue'
import ScheduleFields from './ScheduleFields.vue'
import { scheduleError, scheduleFormOf, schedulePayload } from '../scheduleForm'

// 加入日程 from the AI 分析: the 日程 the AI made of a to-do or found in a mail is shown in the form first, so the user checks
// (and corrects) type, title, time and place before it goes into the company's 日程. `add(body)` saves it: true closes.
const props = defineProps({
  draft: { type: Object, required: true }, // {type, title, start_at, end_at, all_day, location, url, note, undated: the day is a guess}
  add: { type: Function, required: true },
})
const emit = defineEmits(['close'])

const form = scheduleFormOf({ remind_minutes: 60, ...props.draft })
const error = computed(() => scheduleError(form))
const saving = ref(false)

async function submit() {
  if (error.value || saving.value) return
  saving.value = true
  try {
    await props.add(schedulePayload(form))
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <Modal :title="$t('analyze.checkTitle')" width="620px" @close="emit('close')">
    <p class="tip">{{ draft.undated ? $t('analyze.checkTipUndated') : $t('analyze.checkTip') }}</p>
    <form @submit.prevent="submit">
      <ScheduleFields :form="form" autofocus />
    </form>
    <p v-if="error" class="err">{{ error }}</p>
    <template #footer>
      <button class="btn" type="button" :disabled="saving" @click="emit('close')">{{ $t('common.cancel') }}</button>
      <button class="btn primary" type="button" :disabled="!!error || saving" @click="submit">
        {{ saving ? $t('schedule.saving') : $t('analyze.addSchedule') }}
      </button>
    </template>
  </Modal>
</template>

<style scoped>
.tip { margin: 0 0 14px; font-size: 12px; line-height: 1.6; color: var(--text-2); }
.err { margin: 10px 0 0; font-size: 12px; color: var(--danger); text-align: right; }
</style>
