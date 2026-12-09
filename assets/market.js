// The Maisha Market: el catálogo real de Wix Stores.
import { createShopStore } from "/js/wix/shop-store.js";
import { addLine, subscribeCart } from "/js/wix/cart-store.js";
import { imgSrc } from "/js/wix/media.js";
import { esc } from "/assets/tienda.js";

const grid = document.getElementById("grid");
const cats = document.getElementById("cats");
const more = document.getElementById("more");
const status = document.getElementById("status");
const shop = createShopStore({ pageSize: 24 });
let pending = null;

function price(p) {
  if (p.fromPrice) return "Desde " + esc(p.price);
  if (p.maxPrice && p.maxPrice !== p.price) return esc(p.price) + " – " + esc(p.maxPrice);
  return esc(p.price) + (p.compareAtPrice ? ` <s>${esc(p.compareAtPrice)}</s>` : "");
}
function tile(p) {
  const href = "producto.html?slug=" + encodeURIComponent(p.slug);
  const img = p.imageUrl ? `<img src="${esc(imgSrc(p.imageUrl, 600, 600))}" alt="${esc(p.name)}" loading="lazy">` : '<span class="ph-img"></span>';
  const hover = p.hoverImageUrl ? `<img class="hover" src="${esc(imgSrc(p.hoverImageUrl, 600, 600))}" alt="" loading="lazy">` : "";
  const ribbons = (p.ribbons || []).map((r) => `<span class="ribbon">${esc(r)}</span>`).join("");
  let act;
  if (p.availability === "OUT_OF_STOCK" && !p.preorder) act = `<span class="soldout">Agotado</span>`;
  else if (p.quickAddable) act = `<button class="add" type="button" data-add="${esc(p.id)}" data-variant="${esc(p.minPriceVariantId || "")}"${pending === p.id ? " disabled" : ""}>${pending === p.id ? "Agregando…" : "Agregar"}</button>`;
  else act = `<a class="add" href="${href}">Elegir</a>`;
  return `<article class="product">
    <div class="ph"><a href="${href}" aria-label="${esc(p.name)}">${img}${hover}</a>${ribbons ? `<div class="ribbons">${ribbons}</div>` : ""}${act}</div>
    <h3><a href="${href}">${esc(p.name)}</a></h3>
    <p class="pr">${price(p)}</p>
  </article>`;
}

// Orden de la tienda: el de la tienda original de Maisha. Los productos nuevos (no listados) van primero.
const ORDER = ["Tote Bag Nairobi", "Collet Watamu", "Tote Bag Wambui", "Estuche Wambui", "Corazón Sagrado Baby", "Corazón Sagrado Big", "Corazón Sagrado Llavero", "Porta chupetes Baby", "Babero Baby", "Babero Big", "Elefante L", "Elefante M", "Elefante S", "Rinoceronte S", "Jirafa L", "Kesi Petite", "Kesi Medium", "Kesi Big", "Lanyard Masai Mara", "Lanyard Mini Masai Mini", "Estrellita Nyota", "Simio", "Joyero", "Necessaire"];
const rank = (p) => { const i = ORDER.indexOf(p.name); return i < 0 ? -1 : i; };
const ordered = (list) => list.slice().sort((a, b) => rank(a) - rank(b));

function render(s) {
  const cs = s.categories || [];
  cats.innerHTML = cs.length ? [`<button type="button" data-cat="" aria-pressed="${!s.activeCategoryId}">Todos</button>`]
    .concat(cs.map((c) => `<button type="button" data-cat="${esc(c.id)}" aria-pressed="${s.activeCategoryId === c.id}">${esc(c.name)}</button>`)).join("") : "";
  if (s.error && !s.products) { status.innerHTML = 'No pudimos cargar los productos. <button type="button" class="link" data-retry>Reintentar</button>'; grid.innerHTML = ""; return; }
  if (!s.products) { status.textContent = ""; grid.innerHTML = Array.from({ length: 8 }, () => '<div class="product sk"><div class="ph"></div><i></i><i></i></div>').join(""); return; }
  status.textContent = s.products.length ? "" : "No hay productos en esta categoría por ahora.";
  grid.classList.toggle("dim", s.loading);
  grid.innerHTML = ordered(s.products).map(tile).join("");
  more.hidden = !s.hasMore;
  more.disabled = s.loadingMore;
}

cats.addEventListener("click", (e) => { const b = e.target.closest("button[data-cat]"); if (b) shop.setActiveCategoryId(b.dataset.cat || null); });
status.addEventListener("click", (e) => { if (e.target.closest("[data-retry]")) shop.retry(); });
more.addEventListener("click", () => shop.loadMore());
grid.addEventListener("click", (e) => {
  const b = e.target.closest("button[data-add]");
  if (!b) return;
  addLine(b.dataset.add, b.dataset.variant || null, 1).catch(() => {});
});
subscribeCart((c) => { if (c.pendingProductId !== pending) { pending = c.pendingProductId; render(shop.getState()); } });
shop.subscribe(render);
render(shop.getState());
shop.start();
