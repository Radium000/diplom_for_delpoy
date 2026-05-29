import { ROLES } from '@/shared/auth/roles'

export const appRoutes = [
  {
    path: '',
    name: 'home',
    component: () => import('@/pages/home/HomePage.vue'),
    meta: {
      title: 'Главная',
    },
  },
  {
    path: '/auth/login',
    name: 'login',
    component: () => import('@/pages/auth/LoginPage.vue'),
    meta: {
      title: 'Вход',
      requiresGuest: true,
    },
  },
  {
    path: '/auth/register',
    name: 'register',
    component: () => import('@/pages/auth/RegisterPage.vue'),
    meta: {
      title: 'Регистрация',
      requiresGuest: true,
    },
  },
  {
    path: '/catalog',
    name: 'catalog',
    component: () => import('@/pages/catalog/CatalogListPage.vue'),
    meta: {
      title: 'Каталог',
      keepAlive: true,
    },
  },
  {
    path: '/catalog/:id',
    name: 'catalog-detail',
    component: () => import('@/pages/catalog/ContentDetailPage.vue'),
    meta: {
      title: 'Детальная страница контента',
    },
  },
  {
    path: '/users/:userId',
    name: 'user-profile',
    component: () => import('@/pages/users/UserProfilePage.vue'),
    meta: {
      title: 'Профиль пользователя',
    },
  },
  {
    path: '/me/library',
    name: 'my-library',
    component: () => import('@/pages/library/MyLibraryPage.vue'),
    meta: {
      title: 'Моя медиатека',
      requiresAuth: true,
      roles: [ROLES.USER, ROLES.EDITOR, ROLES.ADMIN],
    },
  },
  {
    path: '/me/profile',
    name: 'my-profile',
    component: () => import('@/pages/profile/MyProfilePage.vue'),
    meta: {
      title: 'Мой профиль',
      requiresAuth: true,
      roles: [ROLES.USER, ROLES.EDITOR, ROLES.ADMIN],
    },
  },
  {
    path: '/premium',
    name: 'premium',
    component: () => import('@/pages/premium/PremiumPage.vue'),
    meta: {
      title: 'Premium',
      requiresAuth: true,
      roles: [ROLES.USER, ROLES.EDITOR, ROLES.ADMIN],
    },
  },
  {
    path: '/me/recommendations',
    name: 'my-recommendations',
    component: () => import('@/pages/recommendations/MyRecommendationsPage.vue'),
    meta: {
      title: 'Рекомендации',
      requiresAuth: true,
      roles: [ROLES.USER, ROLES.EDITOR, ROLES.ADMIN],
    },
  },
  {
    path: '/friends',
    name: 'friends',
    component: () => import('@/pages/friends/FriendsPage.vue'),
    meta: {
      title: 'Друзья',
      requiresAuth: true,
      roles: [ROLES.USER, ROLES.EDITOR, ROLES.ADMIN],
    },
  },
  {
    path: '/notifications',
    name: 'notifications',
    component: () => import('@/pages/notifications/NotificationsPage.vue'),
    meta: {
      title: 'Уведомления',
      requiresAuth: true,
      roles: [ROLES.USER, ROLES.EDITOR, ROLES.ADMIN],
    },
  },
  {
    path: '/catalog/manage',
    component: () => import('@/pages/manage/ManageLayoutPage.vue'),
    meta: {
      title: 'Управление каталогом',
      requiresAuth: true,
      roles: [ROLES.EDITOR, ROLES.ADMIN],
    },
    children: [
      {
        path: '',
        redirect: '/catalog/manage/content',
      },
      {
        path: 'content',
        name: 'manage-content',
        component: () => import('@/pages/manage/ManageContentPage.vue'),
        meta: {
          title: 'Управление контентом',
          description: 'Список и базовые операции с контентом (для editor/admin).',
          requiresAuth: true,
          roles: [ROLES.EDITOR, ROLES.ADMIN],
        },
      },
      {
        path: 'content/new/:type?',
        name: 'manage-content-new',
        component: () => import('@/pages/manage/CreateContentPage.vue'),
        meta: {
          title: 'Создание контента',
          description: 'Форма создания типизированного контента.',
          requiresAuth: true,
          roles: [ROLES.EDITOR, ROLES.ADMIN],
        },
      },
      {
        path: 'content/:contentId/edit/:type',
        name: 'manage-content-edit',
        component: () => import('@/pages/manage/EditContentPage.vue'),
        meta: {
          title: 'Редактирование контента',
          description: 'Форма редактирования типизированного контента.',
          requiresAuth: true,
          roles: [ROLES.EDITOR, ROLES.ADMIN],
        },
      },
      {
        path: 'relations',
        name: 'manage-relations',
        component: () => import('@/pages/manage/ManageRelationsPage.vue'),
        meta: {
          title: 'Управление связями',
          description: 'Раздел создания и удаления связей между произведениями.',
          requiresAuth: true,
          roles: [ROLES.EDITOR, ROLES.ADMIN],
        },
      },
      {
        path: 'reference/:resource',
        name: 'manage-reference',
        component: () => import('@/pages/manage/ManageReferencePage.vue'),
        meta: {
          title: 'Управление справочником',
          description: 'Единый раздел CRUD для каталожных справочников.',
          requiresAuth: true,
          roles: [ROLES.EDITOR, ROLES.ADMIN],
        },
      },
      {
        path: 'users',
        name: 'manage-users',
        component: () => import('@/pages/manage/AdminUsersPage.vue'),
        meta: {
          title: 'Управление пользователями',
          description: 'Управление учётными записями пользователей.',
          requiresAuth: true,
          roles: [ROLES.ADMIN],
        },
      },
    ],
  },
  {
    path: '/forbidden',
    name: 'forbidden',
    component: () => import('@/pages/ForbiddenPage.vue'),
    meta: {
      title: 'Доступ запрещен',
    },
  },
]

export const notFoundRoute = {
  path: '/:pathMatch(.*)*',
  name: 'not-found',
  component: () => import('@/pages/NotFoundPage.vue'),
}
