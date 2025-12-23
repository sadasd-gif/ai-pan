import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: () => import('../views/Login.vue')
    },
    {
      path: '/register',
      name: 'Register',
      component: () => import('../views/Register.vue')
    },
    {
      path: '/',
      component: () => import('../views/Layout.vue'),
      redirect: '/files',
      children: [
        {
          path: 'files',
          name: 'Files',
          component: () => import('../views/Files.vue')
        },
        {
          path: 'share',
          name: 'Share',
          component: () => import('../views/Share.vue')
        },
        {
          path: 'recycle',
          name: 'Recycle',
          component: () => import('../views/Recycle.vue')
        },
        {
          path: 'profile',
          name: 'Profile',
          component: () => import('../views/Profile.vue')
        },
        {
          path: 'agent',
          name: 'Agent',
          component: () => import('../views/Agent.vue')
        }
      ]
    },
    {
      path: '/share/view/:id',
      name: 'ShareView',
      component: () => import('../views/ShareView.vue')
    }
  ]
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (!token && to.path !== '/login' && to.path !== '/register' && !to.path.startsWith('/share/')) {
    next('/login')
  } else {
    next()
  }
})

export default router