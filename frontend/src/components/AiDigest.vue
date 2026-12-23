<script setup>
import { useRouter } from 'vue-router'
import { SCHEDULE_MAP } from '../constants'
import { countdown } from '../analysis'

// What the AI 分析 says about one message or mail (analysis.js aiOf): its one-line gist, the to-dos that come from it and the
// 日程 found in it, on the cards of the 消息 and 邮件 tabs. A click on an item whose passage was found in the text (marked)
// asks the card to open and show it (pick); the others, and the link at the end, open the AI 分析 tab to act on them.
const props = defineProps({
  ai: { type: Object, required: true }, // { text, actions, schedules }
  offerId: { type: Number, required: true },
  marked: { type: Set, default: () => new Set() }, // ids of the items whose passage is marked in the text
  active: { type: String, default: '' }, // id of the item whose passage is shown
})
const emit = defineEmits(['pick'])
const router = useRouter()
const open = () => router.push(`/offers/${props.offerId}/analysis`)
const click = (id) => (props.marked.has(id) ? emit('pick', id) : open())
const when = (iso, allDay) => `${iso.slice(5, 10).replace('-', '/')}${allDay || iso.length <= 10 ? '' : ` ${iso.slice(11, 16)}`}`
</script>

<template>
  <div class="ai">
    <div class="head">
      <p class="gist"><span class="badge">✦ AI</span>{{ ai.text }}</p>
      <button type="button" class="to" @click.stop="open">{{ $t('analyze.openAnalysis') }} ›</button>
    </div>
    <ul v-if="ai.actions.length || ai.schedules.length" class="items">
      <li
        v-for="a in ai.actions" :key="a.id" :class="[a.priority, { done: a.confirmed_at, loc: marked.has(a.id), on: active === a.id }]"
        :title="marked.has(a.id) ? $t('analyze.locate') : a.detail" @click.stop="click(a.id)"
      >
        <span class="dot" />
        <span class="kind">{{ $t(`analyze.kind.${a.kind}`) }}</span>
        <span class="title">{{ a.title }}</span>
        <span v-if="a.ignored_at" class="muted">{{ $t('analyze.ignored') }}</span>
        <span v-else-if="a.confirmed_at" class="ok">✓ {{ $t('analyze.confirmed') }}</span>
        <span v-else-if="countdown(a)" class="cd num" :class="[countdown(a).level, { soft: countdown(a).soft }]" :title="$t('analyze.countdown.tip')">⏱ {{ countdown(a).text }}</span>
      </li>
      <li
        v-for="sc in ai.schedules" :key="sc.id" :class="{ done: sc.state, loc: marked.has(sc.id), on: active === sc.id }"
        :title="marked.has(sc.id) ? $t('analyze.locate') : ''" @click.stop="click(sc.id)"
      >
        <span class="dot" :style="{ background: SCHEDULE_MAP[sc.type]?.color }" />
        <span class="kind">{{ SCHEDULE_MAP[sc.type]?.label ?? sc.type }}</span>
        <span class="title">{{ sc.title }}</span>
        <span class="num when">{{ when(sc.start_at, sc.all_day) }}{{ sc.due_time ? ` ${sc.due_time}` : '' }}</span>
        <span v-if="sc.state === 'added'" class="ok">✓ {{ $t('analyze.scheduleAdded') }}</span>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.ai {
  margin-top: 8px; padding: 8px 10px; border-radius: var(--radius-sm);
  background: color-mix(in srgb, var(--accent) 6%, transparent); box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--accent) 14%, transparent);
}
.head { display: flex; align-items: flex-start; gap: 10px; }
.gist { flex: 1; min-width: 0; margin: 0; font-size: 13px; line-height: 1.7; overflow-wrap: anywhere; }
.to { flex: none; padding: 0; border: 0; background: none; font: 12px/22px var(--font); color: var(--muted); cursor: pointer; }
.to:hover { color: var(--accent); }
.badge { display: inline-block; margin-right: 8px; padding: 0 5px; border-radius: 4px; font: 600 10px/16px var(--font); vertical-align: 1px; background: var(--accent-soft); color: var(--accent); }
.items { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 2px; }
.head + .items { margin-top: 6px; padding-top: 6px; border-top: 1px dashed color-mix(in srgb, var(--accent) 18%, transparent); }
.items li { display: flex; align-items: center; gap: 8px; min-width: 0; padding: 2px 4px; margin: 0 -4px; border-radius: 4px; font-size: 12.5px; line-height: 20px; cursor: pointer; }
.items li:hover { background: color-mix(in srgb, var(--accent) 8%, transparent); }
/* found in the text: underlined like the passage it is marked with there */
.items li.loc .title { text-decoration: underline dotted color-mix(in srgb, var(--warn) 70%, transparent); text-underline-offset: 3px; }
.items li.on { background: color-mix(in srgb, var(--warn) 16%, transparent); }
.dot { flex: none; width: 7px; height: 7px; border-radius: 50%; background: var(--muted); }
.high .dot { background: var(--danger); }
.medium .dot { background: var(--warn); }
.low .dot { background: var(--accent); }
.kind { flex: none; font-size: 11px; color: var(--muted); }
.title { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.done .title, .done .kind { opacity: .55; }
.when { flex: none; font-size: 12px; color: var(--text-2); }
.ok { flex: none; margin-left: auto; font-size: 11px; color: var(--ok); }
.cd { flex: none; margin-left: auto; padding: 0 7px; border-radius: 999px; font-size: 11px; line-height: 18px; white-space: nowrap; background: var(--surface-3); color: var(--text-2); }
.cd.soon { background: color-mix(in srgb, var(--warn) 16%, transparent); color: var(--warn); }
.cd.urgent, .cd.over { background: var(--danger-soft); color: var(--danger); }
/* no deadline is known: the time is only a guide */
.cd.soft { background: none; box-shadow: inset 0 0 0 1px var(--surface-3); }
</style>
