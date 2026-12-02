import { createRouter, createWebHistory } from 'vue-router'

export const router = createRouter({
  history: createWebHistory('/expense_manager'),
  routes: [
    { path: '/', component: () => import('./pages/Dashboard.vue') },
    { path: '/budgets', component: () => import('./pages/Budgets.vue') },
    { path: '/telegram', component: () => import('./pages/Telegram.vue') },
    { path: '/:path(.*)*', component: () => import('./pages/NotFound.vue') },
  ],
})
