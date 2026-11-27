// A small task list built only on the exported assets: quick add that reads
// a date, a priority and tags as you type, smart lists, due buckets, a
// repeating task, a recurrence explorer and the list templates. Nothing is
// stored and nothing leaves the page.
// Run `make export PLATFORM=web CATEGORY=tasks` and copy build/web to ./assets first.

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

// --- days: whole numbers, counted from 1 January 1970, Monday is weekday 0 ---

function dayNumber(year, month, day) {
  const y = month <= 2 ? year - 1 : year;
  const era = Math.floor(y / 400);
  const yearOfEra = y - era * 400;
  const dayOfYear = Math.floor((153 * (month > 2 ? month - 3 : month + 9) + 2) / 5) + day - 1;
  return era * 146097 + yearOfEra * 365 + Math.floor(yearOfEra / 4) - Math.floor(yearOfEra / 100) + dayOfYear - 719468;
}

function dateOf(day) {
  const shifted = day + 719468;
  const era = Math.floor(shifted / 146097);
  const dayOfEra = shifted - era * 146097;
  const yearOfEra = Math.floor((dayOfEra - Math.floor(dayOfEra / 1460) + Math.floor(dayOfEra / 36524) - Math.floor(dayOfEra / 146096)) / 365);
  const dayOfYear = dayOfEra - (365 * yearOfEra + Math.floor(yearOfEra / 4) - Math.floor(yearOfEra / 100));
  const shiftedMonth = Math.floor((5 * dayOfYear + 2) / 153);
  const dayOfMonth = dayOfYear - Math.floor((153 * shiftedMonth + 2) / 5) + 1;
  const month = shiftedMonth < 10 ? shiftedMonth + 3 : shiftedMonth - 9;
  return [yearOfEra + era * 400 + (month <= 2 ? 1 : 0), month, dayOfMonth];
}

const weekday = (day) => (((day + 3) % 7) + 7) % 7;

function daysInMonth(year, month) {
  if (month === 2) return year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0) ? 29 : 28;
  return [4, 6, 9, 11].includes(month) ? 30 : 31;
}

// The same day of the month later on, or the month's last day if it is shorter.
function addMonths(day, months) {
  const [fromYear, fromMonth, dayOfMonth] = dateOf(day);
  const index = fromYear * 12 + (fromMonth - 1) + months;
  const year = Math.floor(index / 12);
  const month = index - year * 12 + 1;
  return dayNumber(year, month, Math.min(dayOfMonth, daysInMonth(year, month)));
}

// The first day a repeating task falls on that is later than `after`, always
// counted from `start`, the task's first date.
function nextOccurrence(rule, start, after) {
  const { unit, every, weekdays } = rule;
  if (weekdays && weekdays.length > 0) {
    const firstWeek = start - weekday(start);
    let day = Math.max(after + 1, start);
    while (!weekdays.includes(weekday(day)) || ((day - weekday(day) - firstWeek) / 7) % every !== 0) day += 1;
    return day;
  }
  if (after < start) return start;
  if (unit === "day" || unit === "week") {
    const step = every * (unit === "week" ? 7 : 1);
    return start + (Math.floor((after - start) / step) + 1) * step;
  }
  const months = every * (unit === "year" ? 12 : 1);
  const [startYear, startMonth] = dateOf(start);
  const [afterYear, afterMonth] = dateOf(after);
  const count = Math.floor((afterYear * 12 + afterMonth - (startYear * 12 + startMonth)) / months);
  const candidate = addMonths(start, count * months);
  return candidate > after ? candidate : addMonths(start, (count + 1) * months);
}

function dueBucket(due, today) {
  return data.due_buckets.buckets.find((bucket) =>
    due === null ? !bucket.dated : bucket.dated && (bucket.from ?? -Infinity) <= due - today && due - today <= (bucket.to ?? Infinity));
}

// Rounded down: 100 only when everything is done, at least 1 once anything is.
function percentDone(done, total) {
  if (total <= 0 || done <= 0) return 0;
  return Math.max(1, Math.floor((Math.min(done, total) * 100) / total));
}

function focusMinutes(timer, sessions) {
  let total = 0;
  for (let session = 1; session <= sessions; session += 1) {
    total += timer.work_minutes;
    if (session < sessions) total += session % timer.sessions_before_long_break === 0 ? timer.long_break_minutes : timer.break_minutes;
  }
  return total;
}

function inSmartList(filter, task, today) {
  if (filter.done !== task.done) return false;
  if (filter.buckets && !filter.buckets.includes(dueBucket(task.due, today).id)) return false;
  if (filter.priorities && !filter.priorities.includes(task.priority)) return false;
  return filter.in_list === undefined || filter.in_list === task.inList;
}

// --- quick add: read a date, a priority and tags off the end of the text ---

const lowerAscii = (text) => text.replace(/[A-Z]/g, (letter) => String.fromCharCode(letter.charCodeAt(0) + 32));

function quickAdd(text, today) {
  const rules = data.quick_add;
  const words = text.split(/[ \t\n\r]+/).filter((word) => word.length > 0);
  const dates = new Map(rules.dates.map((item) => [item.phrase, item]));
  const markers = new Map(rules.priorities.map((item) => [item.marker, item.priority]));
  const prefix = rules.tag_prefix;
  let kept = words.length;
  let due = null;
  let priority = null;
  const tags = [];
  while (kept > 0) {
    const last = lowerAscii(words[kept - 1]);
    const pair = kept > 1 ? `${lowerAscii(words[kept - 2])} ${last}` : "";
    const found = dates.get(pair) ?? dates.get(last);
    if (last.startsWith(prefix) && /^[a-z0-9_-]+$/.test(last.slice(prefix.length))) {
      const tag = last.slice(prefix.length);
      if (!tags.includes(tag)) tags.unshift(tag);
      kept -= 1;
    } else if (markers.has(last) && priority === null) {
      priority = markers.get(last);
      kept -= 1;
    } else if (due === null && found) {
      kept -= dates.has(pair) ? 2 : 1;
      due = found.days !== undefined ? today + found.days : today + ((found.weekday - weekday(today) + 6) % 7) + 1;
      if (kept > 0 && rules.joiners.includes(lowerAscii(words[kept - 1]))) kept -= 1;
    } else {
      break;
    }
  }
  if (kept === 0) return { title: words.join(" "), due: null, priority: null, tags: [] };
  return { title: words.slice(0, kept).join(" "), due, priority, tags };
}

// --- state ------------------------------------------------------------------

const now = new Date();
const TODAY = dayNumber(now.getFullYear(), now.getMonth() + 1, now.getDate());
const dark = window.matchMedia("(prefers-color-scheme: dark)");
let data;
let colors = {};
let priorities = {};
const state = { list: "today", template: null, anchor: TODAY + 28, ticked: new Set(), repeatStart: TODAY, repeatRule: "monthly", nextId: 1 };
let tasks = [];

const tint = (colorId) => (colors[colorId] ? colors[colorId][dark.matches ? "dark" : "light"] : undefined);
const pad = (value) => String(value).padStart(2, "0");
const iso = (day) => { const [year, month, date] = dateOf(day); return `${year}-${pad(month)}-${pad(date)}`; };
const fromIso = (text) => { const [year, month, date] = text.split("-").map(Number); return year && month && date ? dayNumber(year, month, date) : null; };

function dateText(day) {
  const [year, month, date] = dateOf(day);
  const options = { weekday: "short", day: "numeric", month: "short", timeZone: "UTC" };
  if (year !== dateOf(TODAY)[0]) options.year = "numeric";
  return new Date(Date.UTC(year, month - 1, date)).toLocaleDateString(undefined, options);
}

function dueText(due) {
  if (due === null) return "";
  if (due === TODAY) return "Today";
  if (due === TODAY + 1) return "Tomorrow";
  if (due === TODAY - 1) return "Yesterday";
  return dateText(due);
}

function addTask(fields) {
  tasks.push({ id: state.nextId, title: "", due: null, priority: "none", tags: [], done: false, inList: true, repeat: null, start: null, ...fields });
  state.nextId += 1;
}

function seedTasks() {
  const everyOtherDay = data.recurrences.recurrences.find((item) => item.id === "every-other-day");
  addTask({ title: "Pay the electricity bill", due: TODAY - 2, priority: "high", tags: ["money"] });
  addTask({ title: "Book a dentist appointment", due: TODAY, priority: "medium" });
  addTask({ title: "Water the plants", due: TODAY, priority: "low", repeat: everyOtherDay, start: TODAY });
  addTask({ title: "Send a birthday card", due: TODAY + 1 });
  addTask({ title: "Renew passport", due: TODAY + 5, priority: "medium" });
  addTask({ title: "Plan the summer holiday", due: TODAY + 30, priority: "low" });
  addTask({ title: "Sort old photos" });
  addTask({ title: "Ask about the leaking tap", inList: false });
  addTask({ title: "Buy stamps", due: TODAY - 1, done: true });
}

// --- tasks tab --------------------------------------------------------------

function renderUnderstood() {
  const box = $("understood");
  const text = $("new-task").value;
  box.replaceChildren();
  if (!text.trim()) return;
  const read = quickAdd(text, TODAY);
  box.append(el("span", read.title, { class: "chip title" }));
  if (read.due !== null) {
    const chip = el("span", dueText(read.due), { class: "chip" });
    chip.style.setProperty("--tint", tint(dueBucket(read.due, TODAY).color));
    chip.prepend(icon("ui-due-date"));
    box.append(chip);
  }
  if (read.priority) {
    const chip = el("span", priorities[read.priority].name, { class: "chip" });
    chip.style.setProperty("--tint", tint(priorities[read.priority].color));
    chip.prepend(icon(`priorities-${read.priority}`));
    box.append(chip);
  }
  for (const tag of read.tags) {
    const chip = el("span", tag, { class: "chip" });
    chip.prepend(icon("ui-tag"));
    box.append(chip);
  }
}

function renderSmartLists() {
  const list = $("smart-lists");
  list.replaceChildren();
  for (const smart of data.smart_lists.lists) {
    const count = tasks.filter((task) => inSmartList(smart.filter, task, TODAY)).length;
    const button = el("button", undefined, { type: "button", "aria-current": String(smart.id === state.list) });
    button.append(icon(`smart-lists-${smart.id}`), el("span", smart.name), el("small", String(count)));
    button.addEventListener("click", () => { state.list = smart.id; renderTasks(); });
    const item = el("li");
    item.append(button);
    list.append(item);
  }
}

function taskRow(task) {
  const row = el("li", undefined, task.done ? { class: "done" } : {});
  const box = el("input", undefined, { type: "checkbox", id: `task-${task.id}` });
  box.checked = task.done;
  box.addEventListener("change", () => toggle(task));
  row.append(box, icon(`priorities-${task.priority}`, tint(priorities[task.priority].color)), el("label", task.title, { for: `task-${task.id}` }));
  if (task.repeat) row.append(icon("ui-repeat"));
  for (const tag of task.tags) row.append(el("span", tag, { class: "tag" }));
  if (task.due !== null) {
    const due = el("small", dueText(task.due));
    if (!task.done) due.style.setProperty("--tint", tint(dueBucket(task.due, TODAY).color));
    row.append(due);
  }
  return row;
}

function toggle(task) {
  if (task.repeat && !task.done) {
    // A repeating task is not finished, it moves on: to the first date after
    // the later of its old date and yesterday, counted from its first date.
    task.due = nextOccurrence(task.repeat.rule, task.start, Math.max(task.due, TODAY - 1));
    $("status").textContent = `"${task.title}" is done for now. It comes round again on ${dateText(task.due)} (${task.repeat.name.toLowerCase()}).`;
  } else {
    task.done = !task.done;
    const message = data.messages.messages.find((item) => item.id === "task-done-2");
    $("status").textContent = task.done ? message.text.replace("{title}", task.title) : "";
  }
  renderTasks();
}

function renderTasks() {
  renderSmartLists();
  const smart = data.smart_lists.lists.find((item) => item.id === state.list);
  const shown = tasks.filter((task) => inSmartList(smart.filter, task, TODAY));
  $("list-name").textContent = smart.name;
  $("list-about").textContent = smart.description;
  const done = tasks.filter((task) => task.done).length;
  $("progress").textContent = `${done} of ${tasks.length} tasks done · ${percentDone(done, tasks.length)}%`;
  const groups = $("task-groups");
  groups.replaceChildren();
  if (shown.length === 0) {
    groups.append(el("p", "Nothing here.", { class: "empty" }));
    return;
  }
  const rank = (task) => priorities[task.priority].rank;
  for (const bucket of data.due_buckets.buckets) {
    const inside = shown.filter((task) => dueBucket(task.due, TODAY).id === bucket.id);
    if (inside.length === 0) continue;
    // Higher priorities first, then earlier dates, then the order they were added.
    inside.sort((a, b) => rank(b) - rank(a) || (a.due ?? 0) - (b.due ?? 0) || a.id - b.id);
    const heading = el("h3", bucket.name);
    heading.style.color = tint(bucket.color);
    const list = el("ul", undefined, { class: "tasks" });
    list.append(...inside.map(taskRow));
    groups.append(heading, list);
  }
}

// --- repeats tab ------------------------------------------------------------

function renderRepeats() {
  const preset = data.recurrences.recurrences.find((item) => item.id === state.repeatRule);
  const dates = $("repeat-dates");
  dates.replaceChildren();
  let day = state.repeatStart - 1; // so the first date itself is listed when the rule allows it
  for (let count = 0; count < 8; count += 1) {
    day = nextOccurrence(preset.rule, state.repeatStart, day);
    dates.append(el("li", `${dateText(day)}  ·  ${iso(day)}`));
  }
  const unit = data.recurrences.units.find((item) => item.id === preset.rule.unit);
  let about = preset.rule.every === 1 ? `Every ${unit.name.toLowerCase()}` : `Every ${preset.rule.every} ${unit.plural}`;
  if (preset.rule.weekdays) about += `, on ${preset.rule.weekdays.length} days of the week`;
  $("repeat-about").textContent = `${about}, counted from ${dateText(state.repeatStart)}. The next eight dates:`;
}

function renderTimers() {
  const list = $("timers");
  list.replaceChildren();
  for (const timer of data.focus_timers.timers) {
    list.append(el("li", `${timer.name}: ${timer.work_minutes} min on, ${timer.break_minutes} off. Four sessions take ${focusMinutes(timer, 4)} minutes.`));
  }
}

// --- templates tab ----------------------------------------------------------

function renderTemplates() {
  const list = $("template-list");
  list.replaceChildren();
  for (const template of data.templates) {
    const button = el("button", undefined, { type: "button", "aria-current": String(template.id === state.template) });
    button.append(icon(`lists-${template.icon}`), el("span", template.name), el("small", template.kind));
    button.addEventListener("click", () => { state.template = template.id; state.ticked = new Set(); renderTemplates(); });
    const item = el("li");
    item.append(button);
    list.append(item);
  }
  renderTemplate();
}

function renderTemplate() {
  const template = data.templates.find((item) => item.id === state.template);
  const area = data.areas.areas.find((item) => item.id === template.area);
  const detail = $("template-detail");
  const title = el("h2", template.name);
  const about = el("p", `${template.description} ${area.name} · ${template.items.length} items`, { class: "meta" });
  detail.replaceChildren(title, about);

  if (template.kind === "project") {
    const label = el("label", template.anchor.label);
    const input = el("input", undefined, { type: "date", value: iso(state.anchor) });
    input.addEventListener("input", () => { const day = fromIso(input.value); if (day !== null) { state.anchor = day; renderTemplate(); } });
    label.append(input);
    const filters = el("div", undefined, { class: "filters" });
    filters.append(label);
    const list = el("ul", undefined, { class: "tasks" });
    for (const item of template.items) {
      const due = state.anchor + item.offset;
      const row = el("li");
      const when = el("small", dueText(due));
      when.style.setProperty("--tint", tint(dueBucket(due, TODAY).color));
      row.append(el("label", item.text), when);
      list.append(row);
    }
    detail.append(filters, list);
    return;
  }

  if (template.kind === "routine") {
    const preset = data.recurrences.recurrences.find((item) => item.id === template.recurrence);
    const next = nextOccurrence(preset.rule, TODAY, TODAY);
    detail.append(el("p", `${preset.name}. Started today, it comes round again on ${dateText(next)}.`, { class: "meta" }));
  }
  const progress = el("p", undefined, { class: "meta" });
  const bar = el("div", undefined, { class: "bar" });
  const fill = el("div");
  bar.append(fill);
  const update = () => {
    const percent = percentDone(state.ticked.size, template.items.length);
    progress.textContent = `${state.ticked.size} of ${template.items.length} ticked · ${percent}%`;
    fill.style.width = `${percent}%`;
  };
  detail.append(bar, progress);
  let section;
  let list;
  template.items.forEach((item, index) => {
    if (index === 0 || item.section !== section) {
      section = item.section;
      if (section) detail.append(el("h3", section));
      list = el("ul", undefined, { class: "tasks" });
      detail.append(list);
    }
    const row = el("li");
    const box = el("input", undefined, { type: "checkbox", id: `item-${index}` });
    box.checked = state.ticked.has(index);
    box.addEventListener("change", () => {
      if (box.checked) state.ticked.add(index); else state.ticked.delete(index);
      row.classList.toggle("done", box.checked);
      update();
    });
    row.append(box, el("label", item.text, { for: `item-${index}` }));
    list.append(row);
  });
  update();
}

// --- start ------------------------------------------------------------------

function showTab(name) {
  for (const button of $("tabs").children) button.setAttribute("aria-pressed", String(button.dataset.tab === name));
  for (const id of ["tasks", "repeats", "templates"]) $(id).hidden = id !== name;
}

function renderAll() {
  renderUnderstood(); renderTasks(); renderRepeats(); renderTimers(); renderTemplates();
}

async function start() {
  const [bundle, sprite] = await Promise.all([loadJson("data/tasks.json"), loadSvg("icons.svg")]);
  data = bundle;
  document.body.prepend(sprite);
  colors = Object.fromEntries(data.palette.colors.map((color) => [color.id, color]));
  priorities = Object.fromEntries(data.priorities.priorities.map((priority) => [priority.id, priority]));
  state.template = data.templates.find((template) => template.id === "moving-house").id;
  seedTasks();

  $("new-task").addEventListener("input", renderUnderstood);
  $("add").addEventListener("submit", (event) => {
    event.preventDefault();
    const text = $("new-task").value;
    if (!text.trim()) return;
    const read = quickAdd(text, TODAY);
    addTask({ title: read.title, due: read.due, priority: read.priority ?? "none", tags: read.tags, inList: false });
    $("new-task").value = "";
    state.list = "all";
    $("status").textContent = `Added "${read.title}" to the inbox.`;
    renderUnderstood();
    renderTasks();
  });

  const rules = $("repeat-rule");
  for (const preset of data.recurrences.recurrences) rules.append(el("option", preset.name, { value: preset.id }));
  rules.value = state.repeatRule;
  rules.addEventListener("change", () => { state.repeatRule = rules.value; renderRepeats(); });
  // Start on the 31st of last January, where short months show what the arithmetic does.
  state.repeatStart = dayNumber(dateOf(TODAY)[0], 1, 31);
  $("repeat-start").value = iso(state.repeatStart);
  $("repeat-start").addEventListener("input", (event) => {
    const day = fromIso(event.target.value);
    if (day === null) return;
    state.repeatStart = day;
    renderRepeats();
  });

  for (const button of $("tabs").children) button.addEventListener("click", () => showTab(button.dataset.tab));
  dark.addEventListener("change", renderAll);

  const tips = data.tips.tips;
  $("tip").textContent = `Tip: ${tips[TODAY % tips.length].text}`;
  renderAll();
}

start().catch((error) => {
  const box = $("error");
  box.hidden = false;
  box.textContent = `Could not load the assets (${error.message}). Run "make export PLATFORM=web CATEGORY=tasks" and copy build/web to the assets folder next to this page.`;
});
