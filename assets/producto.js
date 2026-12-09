// Ficha de un producto de The Maisha Market.
import { createProductDetailStore } from "/js/wix/product-detail-store.js";
import { imgSrc } from "/js/wix/media.js";
import { esc } from "/assets/tienda.js";

const root = document.getElementById("pdp");
const slug = new URLSearchParams(location.search).get("slug") || "";
const store = createProductDetailStore({ slug });
let active = 0;
let built = false;

function build(s) {
  const p = s.product;
  document.title = p.name + " · The Maisha Market";
  const tmp = document.createElement("div"); tmp.innerHTML = p.descriptionHtml || "";
  const md = document.querySelector('meta[name="description"]');
  if (md) md.setAttribute("content", (tmp.textContent || "").trim().split("\n")[0].slice(0, 160));
  const gal = p.gallery || [];
  root.innerHTML = `
  <div class="pdp-media">
    <div class="main-img">${gal.length ? `<img id="main" src="${esc(imgSrc(gal[0], 1000, 1000))}" alt="${esc(p.name)}">` : '<span class="ph-img"></span>'}</div>
    ${gal.length > 1 ? `<div class="thumbs">${gal.map((g, i) => `<button type="button" data-thumb="${i}" aria-label="Foto ${i + 1}" aria-pressed="${i === 0}"><img src="${esc(imgSrc(g, 160, 160))}" alt=""></button>`).join("")}</div>` : ""}
  </div>
  <div class="pdp-info">
    ${(p.ribbons || []).map((r) => `<span class="ribbon">${esc(r)}</span>`).join("")}
    <h1 class="h2">${esc(p.name)}</h1>
    <p class="pdp-price"><span id="price"></span> <s id="was"></s></p>
    <div id="opts"></div>
    <div id="mods"></div>
    <div class="buy">
      <div class="qty" id="qty"></div>
      <button class="btn btn-donate" type="button" id="add"></button>
    </div>
    <p class="note" id="note"></p>
    <p class="cart-err" id="err" role="alert"></p>
    <div class="desc">${p.descriptionHtml || ""}</div>
    ${(p.infoSections || []).map((x) => `<details><summary>${esc(x.title)}</summary><div>${x.html || ""}</div></details>`).join("")}
    <div class="solid"><b>Compra con sentido</b><span>Lo recaudado ayuda a mantener la casa de acogida para Madres Maisha en Kibera.</span></div>
  </div>`;
  const mods = root.querySelector("#mods");
  mods.innerHTML = (p.modifiers || []).map((m) => m.type === "text"
    ? `<label class="field">${esc(m.title || m.name)}${m.mandatory ? "" : " <small>(opcional)</small>"}<textarea rows="2" data-mod="${esc(m.key)}"${m.maxChars ? ` maxlength="${m.maxChars}"` : ""}></textarea></label>`
    : `<fieldset class="chipset"><legend>${esc(m.name)}</legend>${m.choices.map((c) => `<button type="button" data-modc="${esc(m.key)}" data-val="${esc(c.key)}">${esc(c.name)}</button>`).join("")}</fieldset>`).join("");
  built = true;
}

function render(s) {
  if (!s.product) {
    root.innerHTML = s.notFound
      ? '<div class="empty"><h1 class="h2">Este producto ya no está disponible</h1><p><a class="btn btn-navy" href="market.html">Ver la tienda</a></p></div>'
      : '<div class="pdp-media"><div class="main-img sk"></div></div><div class="pdp-info"><i class="skl"></i><i class="skl short"></i></div>';
    return;
  }
  if (!built) build(s);
  root.querySelector("#price").textContent = s.price;
  root.querySelector("#was").textContent = s.compareAtPrice || "";
  if (s.imageUrl) { const m = root.querySelector("#main"); if (m) m.src = imgSrc(s.imageUrl, 1000, 1000); }
  root.querySelector("#opts").innerHTML = s.optionGroups.map((g) => `<fieldset class="chipset"><legend>${esc(g.name)}</legend>${g.choices.map((c) =>
    `<button type="button" data-option="${esc(g.id)}" data-choice="${esc(c.choiceId)}" aria-pressed="${c.selected}"${!c.inStock || !c.exists ? " disabled" : ""}${g.isColor && c.colorCode ? ` style="--sw:${esc(c.colorCode)}" class="sw"` : ""}>${esc(c.name)}</button>`).join("")}</fieldset>`).join("");
  root.querySelectorAll("[data-modc]").forEach((b) => b.setAttribute("aria-pressed", String(s.modifierValues[b.dataset.modc] === b.dataset.val)));
  root.querySelector("#qty").innerHTML = `<button type="button" data-step="-1" aria-label="Menos"${s.quantity <= 1 ? " disabled" : ""}>−</button><span>${s.quantity}</span><button type="button" data-step="1" aria-label="Más"${s.quantity >= s.maxQuantity ? " disabled" : ""}>+</button>`;
  const add = root.querySelector("#add");
  add.disabled = !s.canAdd || s.adding;
  add.textContent = s.adding ? "Agregando…" : s.isPreorder ? "Reservar" : (!s.canAdd && s.remaining === 0 ? "Agotado" : "Agregar al carrito");
  const notes = [];
  if (!s.canAdd && s.blockedReason) notes.push(s.blockedReason);
  if (s.preorderMessage) notes.push(s.preorderMessage);
  if (s.remaining != null && s.remaining > 0 && s.remaining <= 5) notes.push(`Quedan ${s.remaining}`);
  root.querySelector("#note").textContent = notes.join(" · ");
  root.querySelector("#err").textContent = s.error || "";
}

root.addEventListener("click", (e) => {
  const b = e.target.closest("button");
  if (!b) return;
  if (b.dataset.thumb) {
    const g = store.getState().product.gallery;
    active = Number(b.dataset.thumb);
    root.querySelector("#main").src = imgSrc(g[active], 1000, 1000);
    root.querySelectorAll("[data-thumb]").forEach((t) => t.setAttribute("aria-pressed", String(t === b)));
  } else if (b.dataset.option) store.selectOption(b.dataset.option, b.dataset.choice);
  else if (b.dataset.modc) store.setModifier(b.dataset.modc, b.dataset.val);
  else if (b.dataset.step) store.setQuantity(store.getState().quantity + Number(b.dataset.step));
  else if (b.id === "add") store.add().catch(() => {});
});
root.addEventListener("input", (e) => { const t = e.target.closest("[data-mod]"); if (t) store.setModifier(t.dataset.mod, t.value); });
store.subscribe(render);
render(store.getState());
store.start();
