// A small journal front page built only on the exported assets: the prompt of
// the day, a mood check-in with matching emotions and activity tags, a streak
// counter, and the prompts and templates to browse. Nothing is stored and
// nothing leaves the page.
// Run `make export PLATFORM=web CATEGORY=journal` and copy build/web to ./assets first.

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

// --- days: whole numbers, counted from 1 January 1970 ----------------------

function dayNumber(year, month, day) {
  const y = month <= 2 ? year - 1 : year;
  const era = Math.floor(y / 400);
  const yearOfEra = y - era * 400;
  const dayOfYear = Math.floor((153 * (month > 2 ? month - 3 : month + 9) + 2) / 5) + day - 1;
  return era * 146097 + yearOfEra * 365 + Math.floor(yearOfEra / 4) - Math.floor(yearOfEra / 100) + dayOfYear - 719468;
}

const gcd = (a, b) => (b === 0 ? a : gcd(b, a % b));

// A little over six tenths of the list, moved up until it shares no factor
// with the count: every prompt comes round once before any repeats.
function promptStep(count) {
  if (count <= 1) return 1;
  let step = Math.floor((count * 618) / 1000) + 1;
  while (gcd(step, count) !== 1) step += 1;
  return step;
}

function promptIndex(day, count) {
  const index = ((day % count) * promptStep(count)) % count;
  return index < 0 ? index + count : index;
}

// A day with no entry yet does not break the streak: count back from yesterday.
function currentStreak(days, today) {
  const last = days.has(today) ? today : today - 1;
  let length = 0;
  while (days.has(last - length)) length += 1;
  return length;
}

function longestStreak(days) {
  let best = 0;
  for (const start of days) {
    if (days.has(start - 1)) continue;
    let length = 1;
    while (days.has(start + length)) length += 1;
    best = Math.max(best, length);
  }
  return best;
}

// --- state and lookups -----------------------------------------------------

const now = new Date();
const TODAY = dayNumber(now.getFullYear(), now.getMonth() + 1, now.getDate());
const state = { day: TODAY, skip: 0, mood: null, emotions: new Set(), activities: new Set(), written: new Set([TODAY - 1, TODAY - 2, TODAY - 3, TODAY - 6]), theme: null, template: null };
const dark = window.matchMedia("(prefers-color-scheme: dark)");
let data, lookup;

function buildLookups() {
  const byId = (items) => new Map(items.map((item) => [item.id, item]));
  lookup = { theme: byId(data.themes.themes), color: byId(data.palette.colors), scale: byId(data.scales.scales), template: byId(data.templates) };
}

const colorOf = (id) => lookup.color.get(id)[dark.matches ? "dark" : "light"];

// --- today -----------------------------------------------------------------

function renderPrompt() {
  const prompt = data.prompts[promptIndex(state.day + state.skip, data.prompts.length)];
  $("prompt-theme").textContent = lookup.theme.get(prompt.theme).name + (prompt.depth === "deep" ? " · takes a little longer" : "");
  $("prompt-text").textContent = prompt.text;
  $("prompt-text").dataset.prompt = prompt.id;
}

function renderMoods() {
  $("moods").replaceChildren();
  for (const mood of data.moods.moods) {
    const button = el("button", undefined, { type: "button", "aria-pressed": String(state.mood === mood.id), "data-mood": mood.id });
    button.style.setProperty("--tint", colorOf(mood.color));
    button.append(icon(`moods-${mood.id}`, colorOf(mood.color)), mood.name);
    button.addEventListener("click", () => { state.mood = mood.id; state.emotions.clear(); renderMoods(); renderFamilies(); });
    $("moods").append(button);
  }
}

function chip(label, iconId, tint, pressed, toggle) {
  const button = el("button", undefined, { type: "button", "aria-pressed": String(pressed) });
  if (iconId) button.append(icon(iconId, tint));
  button.append(label);
  button.addEventListener("click", toggle);
  return button;
}

// Families with the mood's valence come first; words run from mild to strong.
function renderFamilies() {
  const box = $("families");
  box.replaceChildren();
  const mood = data.moods.moods.find((item) => item.id === state.mood);
  if (!mood) return;
  const families = data.emotions.families;
  const ordered = [...families.filter((family) => family.valence === mood.valence), ...families.filter((family) => family.valence !== mood.valence)];
  for (const family of ordered.slice(0, 4)) {
    const title = el("h4", undefined, { "data-family": family.id });
    title.append(icon(`families-${family.id}`, colorOf(family.color)), family.name);
    const chips = el("div", undefined, { class: "chips" });
    const words = data.emotions.emotions.filter((emotion) => emotion.family === family.id).sort((a, b) => a.intensity - b.intensity);
    for (const emotion of words) {
      chips.append(chip(emotion.name, null, null, state.emotions.has(emotion.id), () => {
        state.emotions.has(emotion.id) ? state.emotions.delete(emotion.id) : state.emotions.add(emotion.id);
        renderFamilies();
      }));
    }
    box.append(title, chips);
  }
}

function renderActivities() {
  const box = $("activities");
  box.replaceChildren();
  for (const group of data.activities.groups) {
    const title = el("h4");
    title.append(icon(`groups-${group.id}`), group.name);
    const chips = el("div", undefined, { class: "chips" });
    for (const activity of data.activities.activities.filter((item) => item.group === group.id)) {
      chips.append(chip(activity.name, `activities-${activity.id}`, null, state.activities.has(activity.id), () => {
        state.activities.has(activity.id) ? state.activities.delete(activity.id) : state.activities.add(activity.id);
        renderActivities();
      }));
    }
    box.append(title, chips);
  }
}

function renderStreak() {
  $("days").replaceChildren();
  for (let day = TODAY - 13; day <= TODAY; day += 1) {
    const date = new Date(now.getFullYear(), now.getMonth(), now.getDate() - (TODAY - day));
    const button = el("button", String(date.getDate()), { type: "button", "aria-pressed": String(state.written.has(day)), "aria-label": date.toDateString() });
    button.addEventListener("click", () => { state.written.has(day) ? state.written.delete(day) : state.written.add(day); renderStreak(); });
    $("days").append(button);
  }
  const current = currentStreak(state.written, TODAY);
  const line = $("streak");
  line.replaceChildren(icon("ui-streak"), `${current} ${current === 1 ? "day" : "days"} in a row`);
  line.dataset.current = String(current);
  line.dataset.longest = String(longestStreak(state.written));
  const next = data.streaks.milestones.find((item) => item.days > current);
  $("milestone").textContent = `Longest in these two weeks: ${line.dataset.longest}.` + (next ? ` Next milestone: ${next.days} days.` : "");
}

// --- prompts and templates -------------------------------------------------

function renderList(listId, items, current, label, count, pick) {
  $(listId).replaceChildren();
  for (const item of items) {
    const button = el("button", undefined, { type: "button", "aria-current": String(current === item.id) });
    button.append(label(item), el("small", count(item)));
    button.addEventListener("click", () => pick(item.id));
    const row = el("li");
    row.append(button);
    $(listId).append(row);
  }
}

function renderThemes() {
  const inTheme = (id) => data.prompts.filter((prompt) => prompt.theme === id);
  renderList("theme-list", data.themes.themes, state.theme, (theme) => theme.name, (theme) => String(inTheme(theme.id).length), (id) => { state.theme = id; renderThemes(); });
  const theme = lookup.theme.get(state.theme);
  const detail = $("theme-detail");
  detail.replaceChildren(el("h2", theme.name), el("p", theme.description, { class: "meta" }));
  const list = el("ol");
  for (const prompt of inTheme(theme.id)) {
    const row = el("li", prompt.text, { "data-prompt": prompt.id });
    if (prompt.depth === "deep") row.append(el("span", "deep", { class: "tag" }));
    list.append(row);
  }
  detail.append(list);
}

function renderTemplates() {
  renderList("template-list", data.templates, state.template, (item) => item.name, (item) => `${item.minutes} min`, (id) => { state.template = id; renderTemplates(); });
  const template = lookup.template.get(state.template);
  const detail = $("template-detail");
  detail.replaceChildren(el("h2", template.name), el("p", `${template.description} About ${template.minutes} min.`, { class: "meta" }), el("p", `Good for: ${template.good_for}`));
  for (const section of template.sections) {
    const block = el("div", undefined, { class: "section", "data-section": section.id, "data-kind": section.kind });
    block.append(el("span", section.label, { class: "label" }));
    if (section.hint) block.append(el("p", section.hint, { class: "hint" }));
    if (section.kind === "text") block.append(el("textarea", undefined, { "aria-label": section.label }));
    if (section.kind === "list") for (let line = 1; line <= section.count; line += 1) block.append(el("input", undefined, { type: "text", "aria-label": `${section.label}, line ${line}`, placeholder: `${line}.` }));
    if (section.kind === "mood" || section.kind === "scale") {
      const points = section.kind === "mood" ? data.moods.moods.map((mood) => mood.name) : lookup.scale.get(section.scale).points.map((point) => point.label);
      const row = el("div", undefined, { class: "scale" });
      for (const point of points) {
        const label = el("label");
        label.append(el("input", undefined, { type: "radio", name: `${template.id}-${section.id}` }), point);
        row.append(label);
      }
      block.append(row);
    }
    detail.append(block);
  }
}

// --- start -----------------------------------------------------------------

function showTab(name) {
  for (const button of $("tabs").children) button.setAttribute("aria-pressed", String(button.dataset.tab === name));
  for (const id of ["today", "prompts", "templates"]) $(id).hidden = id !== name;
}

function renderAll() {
  renderPrompt(); renderMoods(); renderFamilies(); renderActivities(); renderStreak(); renderThemes(); renderTemplates();
}

async function start() {
  const [bundle, sprite] = await Promise.all([loadJson("data/journal.json"), loadSvg("icons.svg")]);
  data = bundle;
  document.body.prepend(sprite);
  buildLookups();
  state.theme = data.themes.themes[0].id;
  state.template = data.templates[0].id;

  const pad = (value) => String(value).padStart(2, "0");
  $("date").value = `${now.getFullYear()}-${pad(now.getMonth() + 1)}-${pad(now.getDate())}`;
  $("date").addEventListener("input", (event) => {
    const [year, month, day] = event.target.value.split("-").map(Number);
    if (!year || !month || !day) return;
    state.day = dayNumber(year, month, day);
    state.skip = 0;
    renderPrompt();
  });
  $("another").addEventListener("click", () => { state.skip += 1; renderPrompt(); });
  for (const button of $("tabs").children) button.addEventListener("click", () => showTab(button.dataset.tab));
  dark.addEventListener("change", renderAll);

  const tips = data.tips.tips;
  $("tip").textContent = tips[TODAY % tips.length].text;
  $("support").textContent = data.support.messages.find((message) => message.id === "not-a-substitute").text;
  renderAll();
}

start().catch((error) => {
  const box = $("error");
  box.hidden = false;
  box.textContent = `Could not load the assets (${error.message}). Run "make export PLATFORM=web CATEGORY=journal" and copy build/web to the assets folder next to this page.`;
});
