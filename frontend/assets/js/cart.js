const CART_KEY = 'localfix_cart';

export function getCart() {
  try {
    const raw = localStorage.getItem(CART_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function saveCart(items) {
  localStorage.setItem(CART_KEY, JSON.stringify(items));
  window.dispatchEvent(new CustomEvent('localfix:cart-updated'));
}

export function addToCart(service, quantity = 1) {
  const items = getCart();
  const existing = items.find((i) => i.service_id === service.id);
  const effectivePrice = Number(service.effective_price || service.discount_price || service.price);
  if (existing) {
    existing.quantity = Math.min(20, existing.quantity + quantity);
  } else {
    items.push({
      service_id: service.id,
      title: service.title,
      price: effectivePrice,
      original_price: Number(service.price),
      duration_minutes: service.duration_minutes,
      provider_name: service.provider ? service.provider.business_name : 'Verified LocalFix Pro',
      provider_id: service.provider_id,
      image: service.primary_image || '/assets/images/cat-appliance.jpg',
      quantity,
    });
  }
  saveCart(items);
}

export function updateCartQuantity(serviceId, quantity) {
  let items = getCart();
  if (quantity <= 0) {
    items = items.filter((i) => i.service_id !== serviceId);
  } else {
    items = items.map((i) =>
      i.service_id === serviceId ? { ...i, quantity: Math.min(20, quantity) } : i
    );
  }
  saveCart(items);
}

export function removeFromCart(serviceId) {
  saveCart(getCart().filter((i) => i.service_id !== serviceId));
}

export function clearCart() {
  saveCart([]);
}

export function getCartCount() {
  return getCart().reduce((sum, i) => sum + i.quantity, 0);
}

export function getCartTotals() {
  const subtotal = getCart().reduce((sum, i) => sum + i.price * i.quantity, 0);
  const tax = Math.round(subtotal * 0.05 * 100) / 100;
  return {
    subtotal,
    tax,
    total: Math.round((subtotal + tax) * 100) / 100,
  };
}
