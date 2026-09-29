// A small exercise browser built only on the exported assets.
// Run `make export PLATFORM=web CATEGORY=fitness` and copy build/web to ./assets first.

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

// The sprite holds every icon as <symbol id="<group>-<name>">. Inline it once,
// then any icon is <svg><use href="#equipment-dumbbell"></svg> and takes the
// text colour, because the icons are drawn with currentColor.
function icon(id) {
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("class", "icon");
  svg.setAttribute("aria-hidden", "true");
  const use = document.createElementNS(SVG_NS, "use");
  use.setAttribute("href", `#${id}`);
  svg.append(use);
  return svg;
}

// --- state -----------------------------------------------------------------

const state = { group: null, search: "", homeOnly: false, exercise: null, workout: null };
let data, maps, lookup;

function buildLookups() {
  const byId = (items) => new Map(items.map((item) => [item.id, item]));
  lookup = {
    muscle: byId(data.muscles.muscles),
    equipment: byId(data.equipment.equipment),
    exercise: byId(data.exercises),
  };
}

function visibleExercises() {
  const words = state.search.toLowerCase().trim();
  return data.exercises.filter((exercise) => {
    if (state.group && !exercise.primary_muscles.some((id) => lookup.muscle.get(id).group === state.group)) return false;
    if (state.homeOnly && !exercise.equipment.every((id) => lookup.equipment.get(id).home_friendly)) return false;
    if (!words) return true;
    return [exercise.name, ...exercise.aliases].some((name) => name.toLowerCase().includes(words));
  });
}

// --- exercises -------------------------------------------------------------

function renderGroups() {
  const chips = $("groups");
  chips.replaceChildren();
  const add = (id, name, iconId) => {
    const button = el("button", undefined, { type: "button", "aria-pressed": String(state.group === id) });
    if (iconId) button.append(icon(iconId));
    button.append(name);
    button.addEventListener("click", () => { state.group = id; renderGroups(); renderExerciseList(); });
    chips.append(button);
  };
  add(null, "All", "muscle-groups-full-body");
  for (const group of data.muscles.groups) add(group.id, group.name, `muscle-groups-${group.id}`);
}

function renderExerciseList() {
  const list = $("exercise-list");
  const exercises = visibleExercises();
  list.replaceChildren();
  for (const exercise of exercises) {
    const button = el("button", exercise.name, { type: "button", "aria-current": String(state.exercise === exercise.id) });
    button.append(el("small", exercise.description));
    button.addEventListener("click", () => { state.exercise = exercise.id; renderExerciseList(); renderExercise(); });
    const item = el("li");
    item.append(button);
    list.append(item);
  }
  if (!exercises.length) list.append(el("li", "No exercises match.", { class: "meta", style: "padding:12px 14px" }));
}

// Highlight muscles by id: each muscle in the map is <g id="..." class="muscle">.
function muscleMap(view, activeIds) {
  const svg = maps[view].cloneNode(true);
  for (const id of activeIds) svg.querySelector(`[id="${CSS.escape(id)}"]`)?.classList.add("active");
  return svg;
}

// Exercises without an animation may still have two public-domain photos, the
// start and the end of the movement, and fading between them reads as motion.
// The loop can be paused, and does not start at all for people who have asked
// their system for reduced motion: they get both photos side by side.
let loopTimer;

function photoLoop(exercise) {
  const frames = exercise.photos.map((path, n) => el("img", undefined, {
    src: `${ASSETS}/${path}`,
    alt: `${exercise.name}, ${n === 0 ? "start" : "end"} position`,
  }));
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (frames.length < 2 || reducedMotion) {
    const stills = el("div", undefined, { class: "photos" });
    stills.append(...frames);
    return stills;
  }

  const loop = el("div", undefined, { class: "loop" });
  const stage = el("div", undefined, { class: "loop-stage" });
  stage.append(...frames);
  let index = 0;
  let playing = true;
  const show = () => frames.forEach((frame, n) => frame.classList.toggle("shown", n === index));
  show();
  loopTimer = setInterval(() => {
    if (!playing) return;
    index = (index + 1) % frames.length;
    show();
  }, 1100);

  const toggle = el("button", "Pause", { type: "button" });
  toggle.addEventListener("click", () => {
    playing = !playing;
    toggle.textContent = playing ? "Pause" : "Play";
  });
  loop.append(stage, toggle);
  return loop;
}

// A looping animated WebP. An <img> cannot be paused, so Stop swaps it for a
// still: the first photo when there is one, otherwise nothing. People who
// have asked their system for reduced motion start on the still.
function animation(exercise) {
  const box = el("div", undefined, { class: "loop" });
  const stage = el("div", undefined, { class: "animation-stage" });
  const toggle = el("button", undefined, { type: "button" });
  let playing = !matchMedia("(prefers-reduced-motion: reduce)").matches;
  const show = () => {
    const path = playing ? exercise.animation : exercise.photos?.[0];
    stage.replaceChildren();
    if (path) {
      stage.append(el("img", undefined, {
        src: `${ASSETS}/${path}`,
        alt: playing ? `${exercise.name}, animated demonstration` : `${exercise.name}, start position`,
      }));
    }
    stage.hidden = !path;
    toggle.textContent = playing ? "Stop animation" : "Play animation";
  };
  toggle.addEventListener("click", () => { playing = !playing; show(); });
  show();
  box.append(stage, toggle);
  return box;
}

function renderExercise() {
  const detail = $("exercise-detail");
  const exercise = lookup.exercise.get(state.exercise);
  detail.replaceChildren();
  if (!exercise) { detail.append(el("p", "Pick an exercise.", { class: "meta" })); return; }

  detail.append(el("h2", exercise.name), el("p", exercise.description, { class: "meta" }));
  const tags = el("ul", undefined, { class: "tags" });
  for (const tag of [exercise.level, exercise.category, exercise.mechanic, ...exercise.equipment.map((id) => lookup.equipment.get(id).name)]) {
    if (tag) tags.append(el("li", tag));
  }
  detail.append(tags);

  detail.append(el("h3", "Muscles"));
  const names = (ids) => ids.map((id) => lookup.muscle.get(id).name).join(", ") || "None";
  detail.append(el("p", `Primary: ${names(exercise.primary_muscles)}. Secondary: ${names(exercise.secondary_muscles)}.`));
  const figures = el("div", undefined, { class: "maps" });
  figures.append(muscleMap("front", exercise.primary_muscles), muscleMap("back", exercise.primary_muscles));
  detail.append(figures);

  // An animation is present when the export was made with --animations, and
  // photos with --photos. Prefer the animation; fall back to the photo loop.
  clearInterval(loopTimer);
  if (exercise.animation) {
    detail.append(el("h3", "Movement"));
    detail.append(animation(exercise));
  } else if (exercise.photos?.length) {
    detail.append(el("h3", "Movement"));
    detail.append(photoLoop(exercise));
  }

  detail.append(el("h3", "How to do it"));
  const steps = el("ol");
  // Translations are only present when the export was made with --languages.
  const translated = exercise.translations?.[navigator.language.slice(0, 2)]?.instructions;
  for (const step of translated ?? exercise.instructions) steps.append(el("li", step));
  detail.append(steps);

  for (const [title, items] of [["Tips", exercise.tips], ["Common mistakes", exercise.common_mistakes]]) {
    if (!items.length) continue;
    detail.append(el("h3", title));
    const list = el("ul");
    for (const text of items) list.append(el("li", text));
    detail.append(list);
  }
}

// --- workouts --------------------------------------------------------------

function prescription(item) {
  const amount = "duration_seconds" in item ? `${item.duration_seconds} s`
    : item.reps_min === item.reps_max ? `${item.reps_min} reps` : `${item.reps_min}-${item.reps_max} reps`;
  return item.sets === 1 ? amount : `${item.sets} x ${amount}`;
}

function renderWorkoutList() {
  const list = $("workout-list");
  list.replaceChildren();
  for (const workout of data.workouts) {
    const button = el("button", workout.name, { type: "button", "aria-current": String(state.workout === workout.id) });
    button.append(el("small", `${workout.duration_minutes} min · ${workout.level}`));
    button.addEventListener("click", () => { state.workout = workout.id; renderWorkoutList(); renderWorkout(); });
    const item = el("li");
    item.append(button);
    list.append(item);
  }
}

function renderWorkout() {
  const detail = $("workout-detail");
  const workout = data.workouts.find((w) => w.id === state.workout);
  detail.replaceChildren();
  if (!workout) { detail.append(el("p", "Pick a workout.", { class: "meta" })); return; }
  detail.append(el("h2", workout.name), el("p", workout.description, { class: "meta" }));
  for (const block of workout.blocks) {
    detail.append(el("h3", block.rounds > 1 ? `${block.name}, ${block.rounds} rounds` : block.name));
    const table = el("table");
    const head = el("tr");
    head.append(el("th", "Exercise"), el("th", "Do"), el("th", "Rest"));
    table.append(head);
    for (const item of block.items) {
      const row = el("tr");
      row.append(el("td", lookup.exercise.get(item.exercise).name), el("td", prescription(item)), el("td", `${item.rest_seconds} s`));
      table.append(row);
    }
    detail.append(table);
  }
}

// --- start -----------------------------------------------------------------

function showTab(name) {
  for (const button of $("tabs").children) button.setAttribute("aria-pressed", String(button.dataset.tab === name));
  $("exercises").hidden = name !== "exercises";
  $("workouts").hidden = name !== "workouts";
}

async function start() {
  const [bundle, sprite, front, back] = await Promise.all([
    loadJson("data/fitness.json"),
    loadSvg("icons.svg"),
    loadSvg("svg/muscle-map/front.svg"),
    loadSvg("svg/muscle-map/back.svg"),
  ]);
  data = bundle;
  maps = { front, back };
  document.body.prepend(sprite);
  buildLookups();
  state.exercise = data.exercises[0].id;
  state.workout = data.workouts[0].id;

  $("search").addEventListener("input", (event) => { state.search = event.target.value; renderExerciseList(); });
  $("home-only").addEventListener("change", (event) => { state.homeOnly = event.target.checked; renderExerciseList(); });
  for (const button of $("tabs").children) button.addEventListener("click", () => showTab(button.dataset.tab));

  renderGroups();
  renderExerciseList();
  renderExercise();
  renderWorkoutList();
  renderWorkout();
}

start().catch((error) => {
  const box = $("error");
  box.hidden = false;
  box.textContent = `Could not load the assets (${error.message}). Run "make export PLATFORM=web CATEGORY=fitness" and copy build/web to the assets folder next to this page.`;
});
