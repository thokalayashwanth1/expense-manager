import { createRouter, createWebHistory } from 'vue-router'

export const router = createRouter({
  history: createWebHistory('/expense_manager'),
  routes: [
    { path: '/', component: () => import('./pages/Dashboard.vue') },
    { path: '/expenses', component: () => import('./pages/Expenses.vue') },
    { path: '/budgets', component: () => import('./pages/Budgets.vue') },
    { path: '/dependents', component: () => import('./pages/Dependents.vue') },
    { path: '/categories', component: () => import('./pages/Categories.vue') },
    { path: '/reports', component: () => import('./pages/Reports.vue') },
    { path: '/telegram', component: () => import('./pages/Telegram.vue') },
    { path: '/:path(.*)*', component: () => import('./pages/NotFound.vue') },
  ],
})
