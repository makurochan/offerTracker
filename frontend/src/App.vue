<script setup>
import { reactive, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ConfirmDialog from './components/ConfirmDialog.vue'
import OfferForm from './components/OfferForm.vue'
import SetupDialog from './components/SetupDialog.vue'
import { confirmState } from './confirm'
import { reminders, startReminders } from './reminders'
import { setupState } from './setup'
import { dismissUpdate, lastCheck, updateAvailable, updateNotice, watchUpdates } from './systemUpdate'
import { toasts } from './toast'

const SIDE_KEY = 'side-collapsed'

const router = useRouter()
const route = useRoute()
const showNew = ref(false)
const collapsed = ref(readCollapsed())

// 一级导航记住各自上次停留的页面（含详情页、tab 和筛选），从别的导航切回来时回到那里
const lastPath = reactive({})
const sectionOf = (path) => '/' + path.split('/')[1]
router.afterEach((to) => {
  lastPath[sectionOf(to.path)] = to.fullPath
})
// 已在该导航内时再点一次回到它的首页（例如从公司详情回到列表）
function navTo(section) {
  return sectionOf(route.path) === section ? section : (lastPath[section] ?? section)
}

startReminders(router)
watchUpdates() // 自动检查更新: shows what the backend found; updating still waits for the user

function readCollapsed() {
  try {
    return localStorage.getItem(SIDE_KEY) === '1'
  } catch {
    return false
  }
}

watch(collapsed, (v) => {
  try {
    localStorage.setItem(SIDE_KEY, v ? '1' : '0')
  } catch {
    // 存储不可用时仅失去记忆功能
  }
})

function onCreated(offer) {
  showNew.value = false
  router.push(`/offers/${offer.id}`)
}
</script>

<template>
  <div class="shell">
    <aside class="side" :class="{ collapsed }">
      <div class="head">
        <div class="brand">
          <span class="logo">◆</span>
          <span class="label">Offer Tracker</span>
        </div>
        <button
          class="toggle"
          :title="collapsed ? $t('nav.expand') : $t('nav.collapse')"
          :aria-label="collapsed ? $t('nav.expand') : $t('nav.collapse')"
          :aria-expanded="!collapsed"
          @click="collapsed = !collapsed"
        >{{ collapsed ? '»' : '«' }}</button>
      </div>
      <nav>
        <RouterLink :to="navTo('/')" class="nav" :class="{ on: sectionOf(route.path) === '/' }" :title="collapsed ? $t('nav.overview') : null">
          <span class="ico">▦</span><span class="label">{{ $t('nav.overview') }}</span>
        </RouterLink>
        <RouterLink :to="navTo('/offers')" class="nav" :class="{ on: sectionOf(route.path) === '/offers' }" :title="collapsed ? $t('nav.offers') : null">
          <span class="ico">☰</span><span class="label">{{ $t('nav.offers') }}</span>
        </RouterLink>
        <RouterLink :to="navTo('/calendar')" class="nav" :class="{ on: sectionOf(route.path) === '/calendar' }" :title="collapsed ? $t('nav.calendar') : null">
          <span class="ico">▤</span><span class="label">{{ $t('nav.calendar') }}</span>
          <span v-if="reminders.todayCount" class="nbadge num">{{ reminders.todayCount }}</span>
        </RouterLink>
        <RouterLink :to="navTo('/mail')" class="nav" :class="{ on: sectionOf(route.path) === '/mail' }" :title="collapsed ? $t('nav.mail') : null">
          <span class="ico">✉</span><span class="label">{{ $t('nav.mail') }}</span>
        </RouterLink>
        <RouterLink :to="navTo('/entry-sheets')" class="nav" :class="{ on: sectionOf(route.path) === '/entry-sheets' }" :title="collapsed ? $t('nav.entrySheets') : null">
          <span class="ico">✎</span><span class="label">{{ $t('nav.entrySheets') }}</span>
        </RouterLink>
        <RouterLink :to="navTo('/questions')" class="nav" :class="{ on: sectionOf(route.path) === '/questions' }" :title="collapsed ? $t('nav.questions') : null">
          <span class="ico">？</span><span class="label">{{ $t('nav.questions') }}</span>
        </RouterLink>
        <RouterLink :to="navTo('/ask')" class="nav" :class="{ on: sectionOf(route.path) === '/ask' }" :title="collapsed ? $t('nav.ask') : null">
          <span class="ico">✦</span><span class="label">{{ $t('nav.ask') }}</span>
        </RouterLink>
        <RouterLink :to="navTo('/guide')" class="nav" :class="{ on: sectionOf(route.path) === '/guide' }" :title="collapsed ? $t('nav.guide') : null">
          <span class="ico">ⓘ</span><span class="label">{{ $t('nav.guide') }}</span>
        </RouterLink>
        <RouterLink :to="navTo('/settings')" class="nav" :class="{ on: sectionOf(route.path) === '/settings' }" :title="collapsed ? $t('nav.settings') : null">
          <span class="ico">⚙</span><span class="label">{{ $t('nav.settings') }}</span>
          <span v-if="updateAvailable" class="nbadge update" :title="$t('nav.updateNotice', { n: lastCheck.behind }, lastCheck.behind)">↑</span>
        </RouterLink>
      </nav>
      <!-- a new version was found: the user decides (the settings card lists the changes and asks before updating) -->
      <div v-if="updateNotice" class="update-note">
        <p>{{ $t('nav.updateNotice', { n: lastCheck.behind }, lastCheck.behind) }}</p>
        <div class="acts">
          <RouterLink to="/settings#system" class="btn sm primary">{{ $t('nav.updateView') }}</RouterLink>
          <button type="button" class="btn sm ghost" @click="dismissUpdate">{{ $t('nav.updateLater') }}</button>
        </div>
      </div>
      <button
        class="btn primary new"
        :title="collapsed ? $t('nav.newOffer') : null"
        @click="showNew = true"
      >＋ <span class="label">{{ $t('nav.newOffer') }}</span></button>
    </aside>

    <main class="main">
      <RouterView />
    </main>

    <SetupDialog v-if="setupState.needed" />
    <ConfirmDialog v-if="confirmState.open" />
    <OfferForm v-if="showNew" @close="showNew = false" @saved="onCreated" />

    <div class="toasts">
      <TransitionGroup name="toast">
        <div v-for="t in toasts" :key="t.id" class="toast" :class="t.type">
          <span>{{ t.message }}</span>
          <button v-if="t.action" type="button" class="toast-act" @click="t.action.run()">{{ t.action.label }}</button>
        </div>
      </TransitionGroup>
    </div>
  </div>
</template>

<style scoped>
.shell { display: flex; min-height: 100vh; }
.side {
  position: sticky; top: 0; height: 100vh;
  width: 220px; flex-shrink: 0;
  display: flex; flex-direction: column; gap: 6px;
  padding: 20px 14px;
  background: var(--surface);
  border-right: 1px solid var(--border);
}
.head { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.brand { display: flex; align-items: center; gap: 10px; font-weight: 700; font-size: 15px; padding: 4px 10px 18px; min-width: 0; white-space: nowrap; }
.logo { color: var(--accent); font-size: 18px; }
.toggle {
  flex-shrink: 0; width: 28px; height: 28px; margin-bottom: 18px;
  display: grid; place-items: center;
  border: 0; border-radius: var(--radius-sm); background: none;
  color: var(--muted); font-size: 16px; cursor: pointer;
}
.toggle:hover { background: var(--surface-2); color: var(--text); }
nav { display: flex; flex-direction: column; gap: 2px; }
.nav {
  display: flex; align-items: center; gap: 10px;
  height: 36px; padding: 0 10px; border-radius: var(--radius-sm);
  color: var(--text-2); font-weight: 500;
}
.nav:hover { background: var(--surface-2); color: var(--text); }
.nav.on { background: var(--accent-soft); color: var(--text); }
.nav.on .ico { color: var(--accent); }
.ico { width: 16px; text-align: center; color: var(--muted); }
.nav { position: relative; }
.nbadge {
  margin-left: auto; min-width: 18px; height: 18px; padding: 0 5px; border-radius: 999px;
  display: grid; place-items: center; background: var(--warn); color: #000; font-size: 11px; font-weight: 600;
}
.nbadge.update { background: var(--accent); color: #fff; }
.update-note {
  margin-top: auto; padding: 10px; border-radius: var(--radius-sm);
  background: var(--accent-soft); border: 1px solid var(--border); font-size: 12px; line-height: 1.5;
}
.update-note p { margin: 0 0 8px; color: var(--text); }
.update-note .acts { display: flex; gap: 6px; flex-wrap: wrap; }
.new { margin-top: auto; }
.update-note + .new { margin-top: 8px; }
.main { flex: 1; min-width: 0; }

@media (min-width: 761px) {
  .side { transition: width .2s ease, padding .2s ease; }
  .side.collapsed { width: 64px; padding: 20px 10px; }
  .side.collapsed .head { flex-direction: column; gap: 4px; }
  .side.collapsed .brand { padding: 4px 0 14px; justify-content: center; }
  .side.collapsed .toggle { margin-bottom: 0; }
  .side.collapsed .label { display: none; }
  .side.collapsed .nav { justify-content: center; padding: 0; }
  .side.collapsed .nbadge { position: absolute; top: 2px; right: 4px; min-width: 14px; height: 14px; padding: 0 3px; font-size: 10px; }
  .side.collapsed .new { padding: 0; }
  .side.collapsed .update-note { display: none; }
  .side.collapsed .update-note + .new { margin-top: auto; }
}

.toasts { position: fixed; right: 20px; bottom: 20px; z-index: 100; display: flex; flex-direction: column; gap: 8px; }
.toast {
  min-width: 200px; max-width: 360px; padding: 10px 14px;
  background: var(--surface-3); border: 1px solid var(--border-strong);
  border-left: 3px solid var(--ok); border-radius: var(--radius-sm);
  box-shadow: 0 10px 30px rgba(0, 0, 0, .5); font-size: 13px;
}
.toast { display: flex; align-items: center; gap: 14px; }
.toast > span { flex: 1; }
.toast-act {
  flex: none; padding: 2px 4px; border: 0; background: none; color: var(--accent); font: 600 13px var(--font); cursor: pointer;
}
.toast-act:hover { text-decoration: underline; }
.toast.err { border-left-color: var(--danger); }
.toast.remind { border-left-color: var(--warn); }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateY(8px); }
.toast-enter-active, .toast-leave-active { transition: all .2s; }

@media (max-width: 760px) {
  .shell { flex-direction: column; }
  /* two rows: the logo and ＋ on top, the pages below in one line that scrolls sideways when it does not fit
     (squeezed into one row, the labels broke into one character per line) */
  .side {
    position: sticky; z-index: 10; height: auto; width: 100%;
    flex-direction: row; flex-wrap: wrap; align-items: center; row-gap: 8px; padding: 10px 16px;
    border-right: 0; border-bottom: 1px solid var(--border);
  }
  .head { width: auto; }
  .brand { padding: 0 8px 0 0; }
  .brand span:last-child { display: none; }
  .toggle { display: none; }
  nav { order: 1; flex: 1 1 100%; flex-direction: row; overflow-x: auto; scrollbar-width: thin; }
  .nav { flex-shrink: 0; white-space: nowrap; }
  .new { margin: 0 0 0 auto; padding: 0 10px; white-space: nowrap; }
  .update-note { display: none; }
  .update-note + .new { margin: 0 0 0 auto; }
}
</style>
