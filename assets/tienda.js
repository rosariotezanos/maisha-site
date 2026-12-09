// Carrito de The Maisha Market (Wix Stores): un solo carrito para todo el sitio.
// Se monta en todas las páginas: el botón del carrito del menú abre este panel.
import { subscribeCart, setCartOpen, updateLineQuantity, removeCartLine, goToCheckout } from "/js/wix/cart-store.js";

export const esc = (s) => String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");

const wrap = document.createElement("div");
wrap.innerHTML = `
<div class="drawer" id="drawer" hidden role="dialog" aria-modal="true" aria-labelledby="cart-h">
  <aside tabindex="-1">
    <header><h2 id="cart-h">Tu carrito</h2><button class="x" type="button" data-close aria-label="Cerrar carrito">×</button></header>
    <p class="cart-err" role="alert" hidden></p>
    <div class="lines"></div>
    <div class="cart-foot"></div>
  </aside>
</div>`;
document.body.appendChild(wrap.firstElementChild);
const dr = document.getElementById("drawer");
const panel = dr.querySelector("aside");
const linesEl = dr.querySelector(".lines");
const footEl = dr.querySelector(".cart-foot");
const errEl = dr.querySelector(".cart-err");
let lastFocus = null;
let wasOpen = false;

document.querySelectorAll(".cart-btn").forEach((a) => a.addEventListener("click", (e) => { e.preventDefault(); lastFocus = a; setCartOpen(true); }));
dr.addEventListener("click", (e) => {
  if (e.target === dr || e.target.closest("[data-close]")) { setCartOpen(false); return; }
  const b = e.target.closest("button");
  if (!b) return;
  if (b.dataset.line && b.dataset.q) updateLineQuantity(b.dataset.line, Number(b.dataset.q)).catch(() => {});
  else if (b.dataset.remove) removeCartLine(b.dataset.remove).catch(() => {});
  else if ("checkout" in b.dataset) goToCheckout().catch(() => {});
});
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !dr.hidden) setCartOpen(false); });

subscribeCart((s) => {
  const n = s.cart ? s.cart.itemCount : 0;
  document.querySelectorAll("[data-cart-count]").forEach((el) => { el.textContent = n; el.hidden = !n; });
  dr.hidden = !s.open;
  document.documentElement.style.overflow = s.open ? "hidden" : "";
  if (s.open && !wasOpen) panel.focus();
  if (!s.open && wasOpen && lastFocus) lastFocus.focus();
  wasOpen = s.open;
  errEl.hidden = !s.error;
  errEl.textContent = s.error || "";
  const lines = s.cart ? s.cart.lines : [];
  if (!lines.length) {
    linesEl.innerHTML = '<div class="empty"><p>Tu carrito está vacío.</p><a class="btn btn-navy btn-sm" href="market.html">Ver productos</a></div>';
    footEl.innerHTML = "";
    return;
  }
  const dis = s.busy ? " disabled" : "";
  linesEl.innerHTML = lines.map((l) => `
    <div class="line">
      ${l.imageUrl ? `<img src="${esc(l.imageUrl)}" alt="">` : '<span class="ph-img"></span>'}
      <div><b>${esc(l.productName)}</b>${(l.descriptionLines || []).map((d) => `<span>${esc(d)}</span>`).join("")}
        ${l.status && l.status !== "IN_STOCK" ? '<span class="warn">No disponible en esta cantidad</span>' : ""}
        <div class="qty">
          <button type="button" data-line="${esc(l.lineItemId)}" data-q="${l.quantity - 1}" aria-label="Quitar uno"${dis || (l.quantity <= 1 ? " disabled" : "")}>−</button>
          <span>${l.quantity}</span>
          <button type="button" data-line="${esc(l.lineItemId)}" data-q="${l.quantity + 1}" aria-label="Agregar uno"${dis || (l.availableQuantity != null && l.quantity >= l.availableQuantity ? " disabled" : "")}>+</button>
          <button type="button" class="rm" data-remove="${esc(l.lineItemId)}"${dis}>Quitar</button>
        </div>
      </div>
      <strong>${esc(l.linePrice)}</strong>
    </div>`).join("");
  footEl.innerHTML = `
    <div class="total"><span>Subtotal</span><span>${esc(s.cart.subtotal)}</span></div>
    <p class="small-note">El envío se calcula al pagar.</p>
    <button class="btn btn-donate" type="button" data-checkout${dis}>Ir a pagar</button>`;
});
