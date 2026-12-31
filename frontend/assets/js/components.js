import { getCurrentUser, logout } from './auth.js';
import { getCartCount } from './cart.js';
import { initChatbotWidget } from './chatbot.js';

export function escapeHtml(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

export function statusBadge(status) {
  const clean = escapeHtml(String(status || 'pending'));
  const label = clean.replace(/_/g, ' ');
  return `<span class="lf-badge-status status-${clean}">${label}</span>`;
}

export function showToast(message, type = 'success') {
  let container = document.getElementById('lfToastContainer');
  if (!container) {
    container = document.createElement('div');
    container.id = 'lfToastContainer';
    container.className = 'lf-toast-container';
    document.body.appendChild(container);
  }
  const colorMap = {
    success: 'text-bg-success',
    danger: 'text-bg-danger',
    warning: 'text-bg-warning',
    info: 'text-bg-primary',
  };
  const el = document.createElement('div');
  el.className = `toast align-items-center ${colorMap[type] || 'text-bg-dark'} border-0 show shadow`;
  el.setAttribute('role', 'alert');
  el.innerHTML = `
    <div class="d-flex">
      <div class="toast-body fw-medium">${escapeHtml(message)}</div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" aria-label="Close"></button>
    </div>
  `;
  el.querySelector('.btn-close').addEventListener('click', () => el.remove());
  container.appendChild(el);
  setTimeout(() => el.remove(), 4200);
}

export function renderLayout(activePage = '') {
  const user = getCurrentUser();
  const cartCount = getCartCount();

  const navHost = document.getElementById('lf-navbar');
  if (navHost) {
    let roleLinks = '';
    if (user?.role === 'customer') {
      roleLinks = `
        <li class="nav-item"><a class="nav-link lf-nav-link ${activePage === 'bookings' ? 'active' : ''}" href="/bookings.html">My Bookings</a></li>
        <li class="nav-item"><a class="nav-link lf-nav-link ${activePage === 'profile' ? 'active' : ''}" href="/profile.html">Profile</a></li>
      `;
    } else if (user?.role === 'provider') {
      roleLinks = `
        <li class="nav-item"><a class="nav-link lf-nav-link ${activePage === 'provider' ? 'active' : ''}" href="/provider/dashboard.html">Provider Panel</a></li>
      `;
    } else if (user?.role === 'admin') {
      roleLinks = `
        <li class="nav-item"><a class="nav-link lf-nav-link ${activePage === 'admin' ? 'active' : ''}" href="/admin/dashboard.html">Admin Panel</a></li>
      `;
    }

    const authSection = user
      ? `
        <div class="d-flex align-items-center gap-2">
          <span class="badge bg-light text-dark border px-3 py-2 d-none d-lg-inline-flex align-items-center gap-1">
            <i class="bi bi-person-circle text-primary"></i> ${escapeHtml(user.full_name)} <small class="text-muted">(${escapeHtml(user.role)})</small>
          </span>
          <button id="lfLogoutBtn" class="btn btn-outline-danger btn-sm px-3">Logout</button>
        </div>
      `
      : `
        <div class="d-flex align-items-center gap-2">
          <a href="/provider/register.html" class="btn btn-outline-primary btn-sm d-none d-md-inline-block">Become a Pro</a>
          <a href="/login.html" class="btn btn-outline-dark btn-sm px-3">Login</a>
          <a href="/register.html" class="btn btn-primary btn-sm px-3">Sign Up</a>
        </div>
      `;

    navHost.innerHTML = `
      <nav class="navbar navbar-expand-lg lf-navbar py-2">
        <div class="container">
          <a class="navbar-brand d-flex align-items-center gap-2 fw-bold" href="/index.html">
            <span class="lf-logo-mark">LF</span>
            <span class="lf-brand-font fs-4 text-dark">LOCAL<span class="text-primary">FIX</span></span>
          </a>
          <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#lfNavCollapse">
            <span class="navbar-toggler-icon"></span>
          </button>
          <div class="collapse navbar-collapse" id="lfNavCollapse">
            <ul class="navbar-nav me-auto mb-2 mb-lg-0 ms-lg-4 gap-1">
              <li class="nav-item"><a class="nav-link lf-nav-link ${activePage === 'home' ? 'active' : ''}" href="/index.html">Home</a></li>
              <li class="nav-item"><a class="nav-link lf-nav-link ${activePage === 'services' ? 'active' : ''}" href="/services.html">Services</a></li>
              ${roleLinks}
              <li class="nav-item"><a class="nav-link lf-nav-link ${activePage === 'about' ? 'active' : ''}" href="/about.html">About</a></li>
              <li class="nav-item"><a class="nav-link lf-nav-link ${activePage === 'contact' ? 'active' : ''}" href="/contact.html">Contact</a></li>
            </ul>
            <div class="d-flex align-items-center gap-3">
              ${
                !user || user.role === 'customer'
                  ? `<a href="/cart.html" class="btn btn-light border position-relative" title="Service Cart">
                      <i class="bi bi-bag-check fs-6"></i>
                      <span id="lfCartBadge" class="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-primary">${cartCount}</span>
                    </a>`
                  : ''
              }
              ${authSection}
            </div>
          </div>
        </div>
      </nav>
    `;

    const logoutBtn = document.getElementById('lfLogoutBtn');
    if (logoutBtn) {
      logoutBtn.addEventListener('click', () => logout('/login.html'));
    }
  }

  const footerHost = document.getElementById('lf-footer');
  if (footerHost) {
    footerHost.innerHTML = `
      <footer class="lf-footer">
        <div class="container">
          <div class="row g-4">
            <div class="col-lg-4">
              <div class="d-flex align-items-center gap-2 mb-3">
                <span class="lf-logo-mark">LF</span>
                <span class="lf-brand-font fs-4 text-white">LOCAL<span class="text-primary">FIX</span></span>
              </div>
              <p class="small text-secondary mb-3">
                On-demand verified home services — repairs, deep cleaning, grooming, wellness, and painting delivered at transparent prices.
              </p>
              <div class="d-flex gap-3 fs-5">
                <a href="/services.html" aria-label="Services"><i class="bi bi-grid-fill"></i></a>
                <a href="/about.html" aria-label="About"><i class="bi bi-shield-check"></i></a>
                <a href="/contact.html" aria-label="Contact"><i class="bi bi-headset"></i></a>
              </div>
            </div>
            <div class="col-6 col-lg-2">
              <h6 class="text-white fw-semibold mb-3">Explore</h6>
              <ul class="list-unstyled small d-grid gap-2">
                <li><a href="/services.html">All Services</a></li>
                <li><a href="/services.html?category=ac-repair-and-servicing">AC Repair</a></li>
                <li><a href="/services.html?category=full-home-cleaning">Home Cleaning</a></li>
                <li><a href="/services.html?category=mens-salon">Salon &amp; Spa</a></li>
              </ul>
            </div>
            <div class="col-6 col-lg-3">
              <h6 class="text-white fw-semibold mb-3">Customers &amp; Pros</h6>
              <ul class="list-unstyled small d-grid gap-2">
                <li><a href="/bookings.html">My Bookings</a></li>
                <li><a href="/profile.html">My Profile &amp; Addresses</a></li>
                <li><a href="/provider/register.html">Register as Service Partner</a></li>
                <li><a href="/login.html">Partner / Admin Sign In</a></li>
              </ul>
            </div>
            <div class="col-lg-3">
              <h6 class="text-white fw-semibold mb-3">Support</h6>
              <ul class="list-unstyled small d-grid gap-2">
                <li><a href="/about.html">About LocalFix</a></li>
                <li><a href="/contact.html">Contact &amp; Help Desk</a></li>
                <li class="text-secondary"><i class="bi bi-envelope me-1"></i> support@localfix.com</li>
                <li class="text-secondary"><i class="bi bi-clock me-1"></i> Daily 7:00 AM – 10:00 PM</li>
              </ul>
            </div>
          </div>
          <hr class="border-secondary opacity-25 my-4">
          <div class="d-flex flex-column flex-sm-row justify-content-between small text-secondary">
            <span>&copy; ${new Date().getFullYear()} LocalFix Home Services Marketplace.</span>
            <span>All categories, services, and bookings powered dynamically by MySQL &amp; FastAPI.</span>
          </div>
        </div>
      </footer>
    `;
  }

  window.addEventListener('localfix:cart-updated', () => {
    const badge = document.getElementById('lfCartBadge');
    if (badge) badge.textContent = String(getCartCount());
  });

  initChatbotWidget();
}
