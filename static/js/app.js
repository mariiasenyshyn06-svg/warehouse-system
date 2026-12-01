// Спільні функції для всіх сторінок

/** Запит до REST API. Повертає JSON або кидає помилку з текстом від сервера. */
async function api(method, url, body) {
  const options = { method, headers: {} };
  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  const response = await fetch(url, options);
  if (response.status === 401 && !url.includes("/auth/login")) {
    location.href = "/login";
    throw new Error("Потрібно увійти в систему");
  }
  const data = response.status === 204 ? null : await response.json();
  if (!response.ok) throw new Error(data && data.error ? data.error : `Помилка ${response.status}`);
  return data;
}

/** Екранування тексту, щоб він безпечно вставлявся в HTML. */
function esc(text) {
  return String(text ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

/** 1234.5 → "1 234,50 грн" */
function money(value, withCurrency = true) {
  const text = Number(value || 0).toLocaleString("uk-UA", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  return withCurrency ? `${text} грн` : text;
}

function showAlert(text, type) {
  const box = document.getElementById("alerts");
  box.innerHTML = `<div class="alert alert-${type} alert-dismissible fade show no-print">${esc(text)}
    <button type="button" class="btn-close" data-bs-dismiss="alert"></button></div>`;
  window.scrollTo({ top: 0, behavior: "smooth" });
}
const showError = (err) => showAlert(err.message || err, "danger");
const showSuccess = (text) => showAlert(text, "success");

/** Лічильник непрочитаних сповіщень у меню (для менеджера й адміністратора). */
async function updateBadge() {
  const badge = document.getElementById("notif-badge");
  if (!badge) return;
  try {
    const list = await api("GET", "/api/notifications?unread=1");
    badge.textContent = list.length;
    badge.classList.toggle("d-none", list.length === 0);
  } catch (e) { /* немає прав — нічого не показуємо */ }
}
updateBadge();
