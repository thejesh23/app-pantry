// A small budget planner built only on the exported assets: divide a monthly
// income by a starter budget, turn a bill into a monthly amount, and suggest
// a category for a transaction. Nothing is stored and nothing leaves the page.
// Run `make export PLATFORM=web CATEGORY=budget` and copy build/web to ./assets first.

const ASSETS = "assets";
const SVG_NS = "http://www.w3.org/2000/svg";

const $ = (id) => document.getElementById(id);
const el = (tag, text, attrs = {}) => {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text; // textContent, never innerHTML
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  return node;
};

async function loadJson(path) {
  const response = await fetch(`${ASSETS}/${path}`);
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
  return response.json();
}

async function loadSvg(path) {
  const response = await fetch(`${ASSETS}/${path}`);
  if (!response.ok) throw new Error(`${path}: ${response.status}`);
  const doc = new DOMParser().parseFromString(await response.text(), "image/svg+xml");
  return document.importNode(doc.documentElement, true);
}

// The sprite holds every icon as <symbol id="<group>-<name>">.
function icon(id, tint) {
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("class", "icon");
  svg.setAttribute("aria-hidden", "true");
  if (tint) svg.style.setProperty("--tint", tint);
  const use = document.createElementNS(SVG_NS, "use");
  use.setAttribute("href", `#${id}`);
  svg.append(use);
  return svg;
}

// --- state and lookups -----------------------------------------------------

const state = { kind: "expense", group: null };
const dark = window.matchMedia("(prefers-color-scheme: dark)");
const BUCKET_COLORS = { needs: "blue", wants: "orange", savings: "green" };
let data, lookup;

function buildLookups() {
  const byId = (items) => new Map(items.map((item) => [item.id, item]));
  lookup = {
    group: byId(data.groups.groups),
    category: byId(data.categories),
    color: byId(data.palette.colors),
    bucket: byId(data.options.buckets),
    currency: byId(data.currencies.currencies),
    frequency: byId(data.frequencies.frequencies),
    template: byId(data.budget_templates),
    method: byId(data.methods.methods),
  };
}

const colorOf = (id) => lookup.color.get(id)[dark.matches ? "dark" : "light"];
const tintOf = (group) => colorOf(group.color);

// --- money: whole numbers of the currency's smallest unit ------------------

// Split a total by weights so the parts add up to the total exactly.
function allocate(total, weights) {
  if (total < 0) return allocate(-total, weights).map((part) => -part); // a refund divides like a payment
  const whole = weights.reduce((sum, weight) => sum + weight, 0);
  if (whole <= 0) return weights.map(() => 0);
  const parts = weights.map((weight) => Math.floor((total * weight) / whole));
  const lost = weights.map((weight) => (total * weight) % whole);
  const order = weights.map((_, index) => index).sort((a, b) => lost[b] - lost[a] || a - b);
  const left = total - parts.reduce((sum, part) => sum + part, 0);
  for (const index of order.slice(0, left)) parts[index] += 1;
  return parts;
}

// What an amount paid `timesPerYear` times a year comes to each month.
const perMonth = (amount, timesPerYear) => Math.sign(amount) * Math.floor((Math.abs(amount) * timesPerYear * 2 + 12) / 24);

// "3000", "3,000.50" or "45.5" typed by a person, as minor units. Reads the
// digits as text so no decimal fraction ever passes through floating point.
function toMinor(text, decimals) {
  const match = text.replace(/[\s,']/g, "").match(/^(\d+)(?:\.(\d*))?$/);
  if (!match) return null;
  const fraction = (match[2] ?? "").padEnd(decimals, "0").slice(0, decimals);
  const minor = Number(match[1] + fraction);
  return Number.isSafeInteger(minor) ? minor : null;
}

// Let the browser place the symbol and separators for the user's locale.
function format(minor, currency) {
  return new Intl.NumberFormat(undefined, { style: "currency", currency: currency.code }).format(minor / 10 ** currency.decimals);
}

const currency = () => lookup.currency.get($("currency").value);

// --- plan ------------------------------------------------------------------

function renderPlan() {
  const template = lookup.template.get($("template").value);
  const income = toMinor($("income").value, currency().decimals);
  $("template-name").textContent = template.name;
  const method = template.method ? ` Follows the ${lookup.method.get(template.method).name} method.` : "";
  $("template-about").textContent = template.description + method;
  $("income-note").textContent = income === null ? "Enter an amount using digits, such as 3000 or 2450.50." : "";
  const total = income ?? 0;

  // The bar and legend use the template's stored split per bucket.
  const bucketAmounts = allocate(total, template.split.map((part) => part.percent));
  $("split-bar").replaceChildren();
  $("split-legend").replaceChildren();
  $("split-bar").setAttribute("aria-label", template.split.map((part) => `${part.percent}% ${lookup.bucket.get(part.bucket).name.toLowerCase()}`).join(", "));
  template.split.forEach((part, index) => {
    const color = colorOf(BUCKET_COLORS[part.bucket]);
    const segment = el("span");
    segment.style.width = `${part.percent}%`;
    segment.style.background = color;
    $("split-bar").append(segment);
    const item = el("li", undefined, { "data-bucket": part.bucket });
    const dot = el("span", undefined, { class: "dot" });
    dot.style.background = color;
    item.append(dot, `${lookup.bucket.get(part.bucket).name} ${part.percent}% · ${format(bucketAmounts[index], currency())}`);
    $("split-legend").append(item);
  });

  const amounts = allocate(total, template.allocations.map((item) => item.percent));
  $("allocations").replaceChildren();
  template.allocations.forEach((item, index) => {
    const group = lookup.group.get(item.group);
    const row = el("tr", undefined, { "data-group": group.id });
    const name = el("td");
    const label = el("span", undefined, { class: "with-icon" });
    label.append(icon(`groups-${group.id}`, tintOf(group)), group.name);
    name.append(label);
    row.append(name, el("td", `${item.percent}%`, { class: "num" }), el("td", format(amounts[index], currency()), { class: "num" }));
    $("allocations").append(row);
  });
  $("total").textContent = format(amounts.reduce((sum, amount) => sum + amount, 0), currency());
}

function renderBill() {
  const amount = toMinor($("bill-amount").value, currency().decimals);
  const frequency = lookup.frequency.get($("bill-frequency").value);
  $("bill-result").textContent = amount === null
    ? "Enter an amount using digits."
    : `${format(amount, currency())} ${frequency.label} comes to ${format(perMonth(amount, frequency.per_year), currency())} a month.`;
}

function renderRecurring() {
  $("recurring").replaceChildren();
  for (const item of data.recurring.recurring.slice(0, 12)) {
    const category = lookup.category.get(item.category);
    const row = el("li");
    row.append(icon(`categories-${category.icon}`, tintOf(lookup.group.get(category.group))), item.name, el("small", lookup.frequency.get(item.frequency).name));
    $("recurring").append(row);
  }
}

// --- categories ------------------------------------------------------------

// The longest keyword found as whole words wins; the first category wins a tie.
function suggestCategory(text, kind) {
  const padded = ` ${text.toLowerCase().split(/[^\p{L}\p{N}]+/u).filter(Boolean).join(" ")} `;
  let best, length = 0;
  for (const category of data.categories) {
    if (kind && category.kind !== kind) continue;
    for (const keyword of category.keywords) {
      if (keyword.length > length && padded.includes(` ${keyword} `)) [best, length] = [category, keyword.length];
    }
  }
  return best;
}

function renderSuggestion() {
  const text = $("describe").value.trim();
  const box = $("suggestion");
  box.replaceChildren();
  delete box.dataset.category;
  if (!text) return;
  const category = suggestCategory(text, state.kind);
  if (!category) {
    box.append("No suggestion. Pick a category from the list.");
    return;
  }
  const group = lookup.group.get(category.group);
  box.dataset.category = category.id;
  box.append(icon(`categories-${category.icon}`, tintOf(group)), `Suggested: ${category.name}, in ${group.name}`);
  state.group = group.id;
  renderGroupList();
  renderGroup();
}

function renderKinds() {
  $("kinds").replaceChildren();
  for (const kind of data.options.kinds.filter((item) => item.id !== "transfer")) {
    const button = el("button", kind.name, { type: "button", "aria-pressed": String(state.kind === kind.id) });
    button.addEventListener("click", () => {
      state.kind = kind.id;
      state.group = data.groups.groups.find((group) => group.kind === kind.id).id;
      renderKinds(); renderGroupList(); renderGroup(); renderSuggestion();
    });
    $("kinds").append(button);
  }
}

function renderGroupList() {
  $("group-list").replaceChildren();
  for (const group of data.groups.groups.filter((item) => item.kind === state.kind)) {
    const button = el("button", undefined, { type: "button", "aria-current": String(state.group === group.id) });
    const count = data.categories.filter((category) => category.group === group.id).length;
    button.append(icon(`groups-${group.id}`, tintOf(group)), group.name, el("small", String(count)));
    button.addEventListener("click", () => { state.group = group.id; renderGroupList(); renderGroup(); });
    const item = el("li");
    item.append(button);
    $("group-list").append(item);
  }
}

function renderGroup() {
  const group = lookup.group.get(state.group);
  const detail = $("group-detail");
  detail.replaceChildren();
  const title = el("div", undefined, { class: "title" });
  title.append(icon(`groups-${group.id}`, tintOf(group)), el("h2", group.name));
  const bucket = group.bucket ? ` Counts as ${lookup.bucket.get(group.bucket).name.toLowerCase()}.` : "";
  detail.append(title, el("p", group.description + bucket, { class: "meta" }));
  for (const category of data.categories.filter((item) => item.group === group.id)) {
    const block = el("div", undefined, { class: "category", "data-category": category.id });
    block.append(icon(`categories-${category.icon}`, tintOf(group)), el("strong", category.name), el("p", category.description));
    if (category.keywords.length) block.append(el("p", `Suggested by: ${category.keywords.join(", ")}`, { class: "keywords" }));
    detail.append(block);
  }
}

// --- start -----------------------------------------------------------------

function showTab(name) {
  for (const button of $("tabs").children) button.setAttribute("aria-pressed", String(button.dataset.tab === name));
  for (const id of ["plan", "categories"]) $(id).hidden = id !== name;
}

function renderAll() {
  renderPlan(); renderBill(); renderRecurring(); renderGroupList(); renderGroup(); renderSuggestion();
}

async function start() {
  const [bundle, sprite] = await Promise.all([loadJson("data/budget.json"), loadSvg("icons.svg")]);
  data = bundle;
  document.body.prepend(sprite);
  buildLookups();
  state.group = data.groups.groups[0].id;

  for (const item of data.currencies.currencies) $("currency").append(el("option", `${item.code} · ${item.name}`, { value: item.id }));
  for (const item of data.budget_templates) $("template").append(el("option", item.name, { value: item.id }));
  for (const item of data.frequencies.frequencies) $("bill-frequency").append(el("option", item.name, { value: item.id }));
  $("template").value = "balanced";
  $("bill-frequency").value = "weekly";

  for (const id of ["income", "template"]) $(id).addEventListener("input", renderPlan);
  $("currency").addEventListener("input", () => { renderPlan(); renderBill(); });
  for (const id of ["bill-amount", "bill-frequency"]) $(id).addEventListener("input", renderBill);
  $("describe").addEventListener("input", renderSuggestion);
  for (const button of $("tabs").children) button.addEventListener("click", () => showTab(button.dataset.tab));
  dark.addEventListener("change", renderAll);

  renderKinds();
  renderAll();
}

start().catch((error) => {
  const box = $("error");
  box.hidden = false;
  box.textContent = `Could not load the assets (${error.message}). Run "make export PLATFORM=web CATEGORY=budget" and copy build/web to the assets folder next to this page.`;
});
