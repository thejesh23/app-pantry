// A small habit library browser built only on the exported assets.
// Run `make export PLATFORM=web CATEGORY=habits` and copy build/web to ./assets first.

const ASSETS = "assets";
const SVG_NS = "http://www.w3.org/2000/svg";

const $ = (id) => document.getElementById(id);
const el = (tag, text, attrs = {}) => {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text; // textContent, never innerHTML
  for (const [key, value] of Object.entries(attrs)) node.setAttribute(key, value);
  return node;
};

// --- loading ---------------------------------------------------------------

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

// The sprite holds every icon as <symbol id="<group>-<name>">. Icons are drawn
// with currentColor, so `tint` colours one by setting a CSS variable.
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

const state = { area: null, search: "", easyOnly: false, habit: null, routine: null, challenge: null };
let data, lookup;
const dark = matchMedia("(prefers-color-scheme: dark)");

function buildLookups() {
  const byId = (items) => new Map(items.map((item) => [item.id, item]));
  lookup = {
    area: byId(data.areas.areas),
    color: byId(data.palette.colors),
    unit: byId(data.units.units),
    habit: byId(data.habits),
    frequency: byId(data.habit_options.frequencies),
    time: byId(data.habit_options.times_of_day),
  };
}

// An area's colour from the palette: `light` on light backgrounds, `dark` on dark.
function areaColor(areaId) {
  const entry = lookup.color.get(lookup.area.get(areaId).color);
  return dark.matches ? entry.dark : entry.light;
}

// "8 glasses", "10 minutes", "At most 2 cups" or "Done or not".
function targetText(habit, target = habit.target) {
  let amount;
  if (habit.tracking === "duration") {
    amount = `${target} minute${target === 1 ? "" : "s"}`;
  } else if (habit.tracking === "count") {
    const unit = lookup.unit.get(habit.unit);
    amount = `${target.toLocaleString("en-US")} ${target === 1 ? unit.name : unit.plural}`;
  } else {
    return "Done or not";
  }
  return habit.kind === "quit" ? `At most ${amount}` : amount;
}

function scheduleText(habit) {
  if (habit.frequency === "times-per-week") return `${habit.times_per_week} times a week`;
  return lookup.frequency.get(habit.frequency).name;
}

function visibleHabits() {
  const words = state.search.toLowerCase().trim();
  return data.habits.filter((habit) => {
    if (state.area && habit.area !== state.area) return false;
    if (state.easyOnly && habit.difficulty !== "easy") return false;
    return !words || habit.name.toLowerCase().includes(words) || habit.description.toLowerCase().includes(words);
  });
}

// --- habits ----------------------------------------------------------------

function renderAreas() {
  const chips = $("areas");
  chips.replaceChildren();
  const add = (id, name, node) => {
    const button = el("button", undefined, { type: "button", "aria-pressed": String(state.area === id) });
    if (node) button.append(node);
    button.append(name);
    button.addEventListener("click", () => { state.area = id; renderAreas(); renderHabitList(); });
    chips.append(button);
  };
  add(null, "All");
  for (const area of data.areas.areas) add(area.id, area.name, icon(`areas-${area.id}`, areaColor(area.id)));
}

function listButton(current, iconNode, title, subtitle, onClick) {
  const button = el("button", undefined, { type: "button", "aria-current": String(current) });
  if (iconNode) button.append(iconNode);
  const text = el("span", title);
  text.append(el("small", subtitle));
  button.append(text);
  button.addEventListener("click", onClick);
  const item = el("li");
  item.append(button);
  return item;
}

function renderHabitList() {
  const list = $("habit-list");
  const habits = visibleHabits();
  list.replaceChildren();
  for (const habit of habits) {
    list.append(listButton(state.habit === habit.id, icon(`habits-${habit.icon}`, areaColor(habit.area)), habit.name, habit.description,
      () => { state.habit = habit.id; renderHabitList(); renderHabit(); }));
  }
  if (!habits.length) list.append(el("li", "No habits match.", { class: "meta", style: "padding:12px 14px" }));
}

function facts(pairs) {
  const list = el("dl", undefined, { class: "facts" });
  for (const [term, value] of pairs) list.append(el("dt", term), el("dd", value));
  return list;
}

function renderHabit() {
  const detail = $("habit-detail");
  const habit = lookup.habit.get(state.habit);
  detail.replaceChildren();
  if (!habit) { detail.append(el("p", "Pick a habit.", { class: "meta" })); return; }

  const title = el("div", undefined, { class: "title" });
  title.append(icon(`habits-${habit.icon}`, areaColor(habit.area)), el("h2", habit.name));
  detail.append(title, el("p", habit.description, { class: "meta" }));
  const tags = el("ul", undefined, { class: "tags" });
  for (const tag of [lookup.area.get(habit.area).name, habit.kind, habit.difficulty]) tags.append(el("li", tag));
  detail.append(tags);

  detail.append(facts([
    ["Target", targetText(habit)],
    ["How often", scheduleText(habit)],
    ["When", lookup.time.get(habit.time_of_day).name],
    ["Cue", habit.cue],
    ["Tiny version", habit.tiny_version],
  ]));
  detail.append(el("h3", "Why"), el("p", habit.why));
  detail.append(el("h3", "Tips"));
  const tips = el("ul");
  for (const tip of habit.tips) tips.append(el("li", tip));
  detail.append(tips);
}

// --- routines --------------------------------------------------------------

function renderRoutineList() {
  const list = $("routine-list");
  list.replaceChildren();
  for (const routine of data.routines) {
    list.append(listButton(state.routine === routine.id, icon(`ui-${routine.time_of_day}`), routine.name, `${routine.items.length} habits · about ${routine.minutes} min`,
      () => { state.routine = routine.id; renderRoutineList(); renderRoutine(); }));
  }
}

function renderRoutine() {
  const detail = $("routine-detail");
  const routine = data.routines.find((r) => r.id === state.routine);
  detail.replaceChildren();
  detail.append(el("h2", routine.name), el("p", routine.description, { class: "meta" }), el("h3", "In order"));
  const steps = el("ol");
  for (const item of routine.items) {
    const habit = lookup.habit.get(item.habit);
    steps.append(el("li", `${habit.name} (${targetText(habit).toLowerCase()})${item.note ? `. ${item.note}` : ""}`));
  }
  detail.append(steps);
}

// --- challenges ------------------------------------------------------------

function renderChallengeList() {
  const list = $("challenge-list");
  list.replaceChildren();
  for (const challenge of data.challenges) {
    list.append(listButton(state.challenge === challenge.id, icon("ui-goal"), challenge.name, `${challenge.days} days · ${challenge.difficulty}`,
      () => { state.challenge = challenge.id; renderChallengeList(); renderChallenge(); }));
  }
}

function renderChallenge() {
  const detail = $("challenge-detail");
  const challenge = data.challenges.find((c) => c.id === state.challenge);
  detail.replaceChildren();
  detail.append(el("h2", challenge.name), el("p", challenge.description, { class: "meta" }));
  detail.append(el("h3", "Habits"), el("p", challenge.habits.map((id) => lookup.habit.get(id).name).join(", ")));
  detail.append(el("h3", "Phases"));
  const table = el("table");
  const head = el("tr");
  head.append(el("th", "Days"), el("th", "Phase"), el("th", "Targets"));
  table.append(head);
  for (const phase of challenge.phases) {
    const targets = phase.targets.map((t) => `${lookup.habit.get(t.habit).name}: ${targetText(lookup.habit.get(t.habit), t.target).toLowerCase()}`).join("; ");
    const row = el("tr");
    row.append(el("td", `${phase.from_day}-${phase.to_day}`), el("td", phase.name), el("td", targets || "The habits' own targets"));
    table.append(row);
  }
  detail.append(table);
  // A badge file is named after its achievement id.
  detail.append(el("h3", "Badges to earn"));
  const badges = el("div", undefined, { class: "badge-row" });
  for (const id of ["challenge-1", "challenge-5"]) {
    const achievement = data.achievements.achievements.find((a) => a.id === id);
    badges.append(el("img", undefined, { src: `${ASSETS}/svg/badges/${id}.svg`, alt: `${achievement.name}: ${achievement.description}` }));
  }
  detail.append(badges);
}

// --- start -----------------------------------------------------------------

function showTab(name) {
  for (const button of $("tabs").children) button.setAttribute("aria-pressed", String(button.dataset.tab === name));
  for (const id of ["habits", "routines", "challenges"]) $(id).hidden = id !== name;
}

function renderAll() {
  renderAreas(); renderHabitList(); renderHabit();
  renderRoutineList(); renderRoutine();
  renderChallengeList(); renderChallenge();
}

async function start() {
  const [bundle, sprite] = await Promise.all([loadJson("data/habits.json"), loadSvg("icons.svg")]);
  data = bundle;
  document.body.prepend(sprite);
  buildLookups();
  state.habit = data.habits[0].id;
  state.routine = data.routines[0].id;
  state.challenge = data.challenges[0].id;

  $("search").addEventListener("input", (event) => { state.search = event.target.value; renderHabitList(); });
  $("easy-only").addEventListener("change", (event) => { state.easyOnly = event.target.checked; renderHabitList(); });
  for (const button of $("tabs").children) button.addEventListener("click", () => showTab(button.dataset.tab));
  dark.addEventListener("change", renderAll); // area colours differ between light and dark

  renderAll();
}

start().catch((error) => {
  const box = $("error");
  box.hidden = false;
  box.textContent = `Could not load the assets (${error.message}). Run "make export PLATFORM=web CATEGORY=habits" and copy build/web to the assets folder next to this page.`;
});
