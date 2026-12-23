import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from './views/Dashboard.vue'
import Offers from './views/Offers.vue'
import OfferDetail from './views/OfferDetail.vue'
import EntrySheet from './views/EntrySheet.vue'
import Settings from './views/Settings.vue'
import BenchmarkResearch from './views/BenchmarkResearch.vue'
import Calendar from './views/Calendar.vue'
import Questions from './views/Questions.vue'
import Mail from './views/Mail.vue'
import Guide from './views/Guide.vue'
import Ask from './views/Ask.vue'

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'dashboard', component: Dashboard },
    { path: '/offers', name: 'offers', component: Offers },
    { path: '/offers/:id/:tab(schedule|research|es|analysis|ask|questions|notes|images|messages|mail)?', name: 'offer', component: OfferDetail, props: true },
    { path: '/calendar', name: 'calendar', component: Calendar },
    { path: '/mail', name: 'mail', component: Mail },
    { path: '/entry-sheets', name: 'entry-sheets', component: EntrySheet },
    // older links named a sheet; there is only one ES now, so they keep just the picked version
    { path: '/entry-sheets/:id', redirect: (to) => ({ path: '/entry-sheets', query: to.query }) },
    { path: '/questions', name: 'questions', component: Questions },
    { path: '/ask', name: 'ask', component: Ask },
    { path: '/guide', name: 'guide', component: Guide },
    { path: '/settings', name: 'settings', component: Settings },
    { path: '/settings/benchmark', name: 'benchmark-research', component: BenchmarkResearch },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})
