import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '../views/Dashboard.vue'
import GatewayKeys from '../views/GatewayKeys.vue'
import Providers from '../views/Providers.vue'
import Logs from '../views/Logs.vue'
import Playground from '../views/Playground.vue'
import Login from '../views/Login.vue'
import Security from '../views/Security.vue'

const routes = [
    { path: '/login', component: Login, meta: { public: true } },
    { path: '/', component: Dashboard },
    { path: '/playground', component: Playground },
    { path: '/keys', component: GatewayKeys },
    { path: '/providers', component: Providers },
    { path: '/security', component: Security },
    { path: '/logs', component: Logs },
]

const router = createRouter({
    history: createWebHistory(),
    routes,
})

router.beforeEach((to) => {
    const token = localStorage.getItem('token')
    if (!to.meta.public && !token) {
        return '/login'
    }
})

export default router
