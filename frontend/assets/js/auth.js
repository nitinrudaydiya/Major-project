import { apiRequest } from './api.js';

const USER_KEY = 'localfix_user';
const TOKEN_KEY = 'localfix_token';

export function saveAuthSession(tokenResponse) {
  localStorage.setItem(TOKEN_KEY, tokenResponse.access_token);
  localStorage.setItem(USER_KEY, JSON.stringify(tokenResponse.user));
}

export function getCurrentUser() {
  try {
    const raw = localStorage.getItem(USER_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function isLoggedIn() {
  return Boolean(localStorage.getItem(TOKEN_KEY) && getCurrentUser());
}

export function logout(redirectUrl = '/index.html') {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
  window.location.href = redirectUrl;
}

export async function refreshCurrentUser() {
  if (!localStorage.getItem(TOKEN_KEY)) return null;
  try {
    const user = await apiRequest('/auth/me');
    localStorage.setItem(USER_KEY, JSON.stringify(user));
    return user;
  } catch {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    return null;
  }
}

export function redirectByRole(role) {
  if (role === 'admin') {
    window.location.href = '/admin/dashboard.html';
  } else if (role === 'provider') {
    window.location.href = '/provider/dashboard.html';
  } else {
    window.location.href = '/index.html';
  }
}

export function requireRoleGuard(allowedRoles) {
  const user = getCurrentUser();
  if (!isLoggedIn() || !user) {
    const next = encodeURIComponent(window.location.pathname + window.location.search);
    window.location.href = `/login.html?next=${next}`;
    return null;
  }
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    redirectByRole(user.role);
    return null;
  }
  return user;
}
