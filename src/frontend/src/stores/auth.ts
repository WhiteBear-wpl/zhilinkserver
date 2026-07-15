import { defineStore } from 'pinia';
import { ref, computed } from 'vue';
import { authApi } from '../api';

export interface User {
  id: string;
  username: string;
  role: 'admin' | 'dispatcher' | 'customer' | 'engineer';
  phone?: string;
  email?: string;
  is_active: boolean;
}

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '');
  const user = ref<User | null>(JSON.parse(localStorage.getItem('user') || 'null'));

  const isLoggedIn = computed(() => !!token.value);
  const isAdmin = computed(() => user.value?.role === 'admin');
  const isDispatcher = computed(() => user.value?.role === 'dispatcher');
  const isEngineer = computed(() => user.value?.role === 'engineer');
  const isCustomer = computed(() => user.value?.role === 'customer');
  const isAdminOrDispatcher = computed(() => isAdmin.value || isDispatcher.value);

  async function login(username: string, password: string) {
    const res = await authApi.login({ username, password });
    token.value = res.data.access_token;
    user.value = res.data.user;
    localStorage.setItem('token', res.data.access_token);
    localStorage.setItem('user', JSON.stringify(res.data.user));
    return res.data;
  }

  async function register(data: { username: string; password: string; role: string }) {
    const res = await authApi.register(data);
    token.value = res.data.access_token;
    user.value = res.data.user;
    localStorage.setItem('token', res.data.access_token);
    localStorage.setItem('user', JSON.stringify(res.data.user));
    return res.data;
  }

  function logout() {
    token.value = '';
    user.value = null;
    localStorage.removeItem('token');
    localStorage.removeItem('user');
  }

  async function fetchMe() {
    try {
      const res = await authApi.me();
      user.value = res.data;
      localStorage.setItem('user', JSON.stringify(res.data));
    } catch {
      logout();
    }
  }

  return { token, user, isLoggedIn, isAdmin, isDispatcher, isEngineer, isCustomer, isAdminOrDispatcher, login, register, logout, fetchMe };
});