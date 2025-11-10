/**
 * Vue Router configuration.
 */
import { createRouter, createWebHistory } from 'vue-router'
import Home from '@/views/Home.vue'
import PaperView from '@/views/PaperView.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
  },
  {
    path: '/paper/:id',
    name: 'Paper',
    component: PaperView,
    props: true,
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
