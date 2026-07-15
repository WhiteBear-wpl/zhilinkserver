import { createRouter, createWebHistory } from 'vue-router';

const routes = [
  {
    path: '/login',
    name: 'login',
    component: () => import('../views/LoginView.vue'),
    meta: { guest: true },
  },
  {
    path: '/register',
    name: 'register',
    component: () => import('../views/RegisterView.vue'),
    meta: { guest: true },
  },
  {
    path: '/',
    component: () => import('../layouts/AdminLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'home',
        component: () => import('../views/HomeView.vue'),
      },
      {
        path: 'workorders',
        name: 'workorders',
        component: () => import('../views/WorkOrderList.vue'),
      },
      {
        path: 'workorders/create',
        name: 'workorder-create',
        component: () => import('../views/WorkOrderCreate.vue'),
      },
      {
        path: 'workorders/:id',
        name: 'workorder-detail',
        component: () => import('../views/WorkOrderDetail.vue'),
      },
      {
        path: 'sla-dashboard',
        name: 'sla-dashboard',
        component: () => import('../views/SLADashboard.vue'),
        meta: { roles: ['admin', 'dispatcher'] },
      },
      {
        path: 'users',
        name: 'users',
        component: () => import('../views/UserManagement.vue'),
        meta: { roles: ['admin', 'dispatcher'] },
      },
      {
        path: 'providers',
        name: 'providers',
        component: () => import('../views/ProviderManagement.vue'),
        meta: { roles: ['admin', 'dispatcher'] },
      },
      {
        path: 'sla-rules',
        name: 'sla-rules',
        component: () => import('../views/SLARuleManagement.vue'),
        meta: { roles: ['admin', 'dispatcher'] },
      },
      {
        path: 'notifications',
        name: 'notifications',
        component: () => import('../views/NotificationList.vue'),
      },
    ],
  },
  {
    path: '/mobile',
    component: () => import('../layouts/MobileLayout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'mobile-home',
        component: () => import('../views/mobile/MobileHome.vue'),
      },
      {
        path: 'workorders',
        name: 'mobile-workorders',
        component: () => import('../views/mobile/MobileWorkOrders.vue'),
      },
      {
        path: 'workorders/:id',
        name: 'mobile-workorder-detail',
        component: () => import('../views/mobile/MobileWorkOrderDetail.vue'),
      },
      {
        path: 'sign',
        name: 'mobile-sign',
        component: () => import('../views/mobile/MobileSign.vue'),
      },
      {
        path: 'photo',
        name: 'mobile-photo',
        component: () => import('../views/mobile/MobilePhoto.vue'),
      },
    ],
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, _from, next) => {
  const token = localStorage.getItem('token');
  const user = JSON.parse(localStorage.getItem('user') || 'null');

  if (to.meta.requiresAuth && !token) {
    next('/login');
  } else if (to.meta.guest && token) {
    next('/');
  } else if (to.meta.roles && user && !to.meta.roles.includes(user.role)) {
    next('/');
  } else {
    next();
  }
});

export default router;