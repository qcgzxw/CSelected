import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: () => import('../views/Home.vue')
    },
    {
      path: '/routers',
      name: 'router-list',
      component: () => import('../views/RouterList.vue')
    },
    {
      path: '/routers/cpu',
      name: 'cpu-ranking',
      component: () => import('../views/CPURanking.vue')
    },
    {
      path: '/routers/signal',
      name: 'signal-ranking',
      component: () => import('../views/SignalRanking.vue')
    },
    {
      path: '/routers/:slug',
      name: 'router-detail',
      component: () => import('../views/RouterDetail.vue')
    },
    {
      path: '/compare',
      name: 'compare',
      component: () => import('../views/Compare.vue')
    }
  ]
})

export default router