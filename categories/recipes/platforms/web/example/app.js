// A small recipe book built only on the exported assets: browse and filter
// recipes, scale servings, and build a shopping list from a meal plan.
// Run `make export PLATFORM=web CATEGORY=recipes` and copy build/web to ./assets first.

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
function icon(id) {
  const svg = document.createElementNS(SVG_NS, "svg");
  svg.setAttribute("class", "icon");
  svg.setAttribute("aria-hidden", "true");
  const use = document.createElementNS(SVG_NS, "use");
  use.setAttribute("href", `#${id}`);
  svg.append(use);
  return svg;
}

// --- state and lookups -----------------------------------------------------

const state = { course: null, diet: "", quickOnly: false, search: "", recipe: null, servings: null, plan: null };
let data, lookup;

function buildLookups() {
  const byId = (items) => new Map(items.map((item) => [item.id, item]));
  lookup = {
    recipe: byId(data.recipes),
    ingredient: byId(data.ingredients),
    unit: byId(data.units.units),
    aisle: byId(data.aisles.aisles),
    diet: byId(data.diets.diets),
    allergen: byId(data.allergens.allergens),
    equipment: byId(data.equipment.equipment),
  };
}

const totalMinutes = (recipe) => recipe.prep_minutes + recipe.cook_minutes;

// --- amounts ---------------------------------------------------------------

// 2 -> "2", 0.5 -> "½", 1.5 -> "1½", 0.3 -> "0.3"
function amountText(amount) {
  const whole = Math.floor(amount);
  const part = Math.round((amount - whole) * 100) / 100;
  const fraction = { 0.25: "¼", 0.5: "½", 0.75: "¾" }[part];
  if (fraction) return `${whole > 0 ? whole : ""}${fraction}`;
  return part === 0 ? String(whole) : String(Math.round(amount * 10) / 10);
}

// "400 g spaghetti", "2 onions", "3 cloves garlic", or just the name when there is no amount.
function amountAndName(ingredient, amount, unit) {
  if (amount === undefined) return ingredient.name;
  const many = amount > 1;
  if (unit.kind !== "count") return `${amountText(amount)} ${unit.symbol} ${ingredient.plural}`; // 600 g potatoes
  if (unit.name === "") return `${amountText(amount)} ${many ? ingredient.plural : ingredient.name}`; // a plain count
  return `${amountText(amount)} ${many ? unit.plural : unit.name} ${ingredient.name}`;
}

function ingredientLine(recipe, item, servings) {
  const scaled = item.amount === undefined ? undefined : (item.amount * servings) / recipe.servings;
  let text = amountAndName(lookup.ingredient.get(item.ingredient), scaled, lookup.unit.get(item.unit));
  if (item.note) text += `, ${item.note}`;
  return text + (item.optional ? " (optional)" : "");
}

// --- recipes ---------------------------------------------------------------

function visibleRecipes() {
  const words = state.search.toLowerCase().trim();
  return data.recipes.filter((recipe) => {
    if (state.course && recipe.course !== state.course) return false;
    if (state.diet && !recipe.diets.includes(state.diet)) return false;
    if (state.quickOnly && totalMinutes(recipe) > 30) return false;
    return !words || recipe.name.toLowerCase().includes(words) || recipe.description.toLowerCase().includes(words);
  });
}

function renderCourses() {
  const chips = $("courses");
  chips.replaceChildren();
  const add = (id, name, node) => {
    const button = el("button", undefined, { type: "button", "aria-pressed": String(state.course === id) });
    if (node) button.append(node);
    button.append(name);
    button.addEventListener("click", () => { state.course = id; renderCourses(); renderRecipeList(); });
    chips.append(button);
  };
  add(null, "All");
  const used = new Set(data.recipes.map((recipe) => recipe.course));
  for (const course of data.courses.courses) if (used.has(course.id)) add(course.id, course.name, icon(`courses-${course.id}`));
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

function renderRecipeList() {
  const list = $("recipe-list");
  const recipes = visibleRecipes();
  list.replaceChildren();
  for (const recipe of recipes) {
    list.append(listButton(state.recipe === recipe.id, icon(`courses-${recipe.course}`), recipe.name, `${totalMinutes(recipe)} min · ${recipe.difficulty}`,
      () => { state.recipe = recipe.id; state.servings = recipe.servings; renderRecipeList(); renderRecipe(); }));
  }
  if (!recipes.length) list.append(el("li", "No recipes match.", { class: "meta", style: "padding:12px 14px" }));
}

function renderRecipe() {
  const detail = $("recipe-detail");
  const recipe = lookup.recipe.get(state.recipe);
  detail.replaceChildren();
  if (!recipe) { detail.append(el("p", "Pick a recipe.", { class: "meta" })); return; }

  detail.append(el("h2", recipe.name), el("p", recipe.description, { class: "meta" }));
  const tags = el("ul", undefined, { class: "tags" });
  for (const tag of [`${recipe.prep_minutes} min prep`, `${recipe.cook_minutes} min cooking`, recipe.difficulty, ...recipe.diets.map((id) => lookup.diet.get(id).name)]) tags.append(el("li", tag));
  detail.append(tags);

  // Allergens come from the ingredients. Say so, because brands differ.
  const names = recipe.allergens.map((id) => lookup.allergen.get(id).name);
  detail.append(el("p", `Contains: ${names.join(", ") || "none of the 14 major allergens"}. Based on typical ingredients: check your labels.`, { class: "warning" }));

  detail.append(el("h3", "Ingredients"));
  const stepper = el("div", undefined, { class: "stepper" });
  const fewer = el("button", "−", { type: "button", "aria-label": "Fewer servings" });
  const more = el("button", "+", { type: "button", "aria-label": "More servings" });
  fewer.addEventListener("click", () => { state.servings = Math.max(1, state.servings - 1); renderRecipe(); });
  more.addEventListener("click", () => { state.servings += 1; renderRecipe(); });
  stepper.append(fewer, el("span", `Serves ${state.servings}`, { id: "servings" }), more);
  detail.append(stepper);
  const lines = el("ul", undefined, { id: "ingredient-lines" });
  for (const item of recipe.ingredients) lines.append(el("li", ingredientLine(recipe, item, state.servings)));
  detail.append(lines);

  if (recipe.equipment.length) {
    detail.append(el("h3", "Equipment"), el("p", recipe.equipment.map((id) => lookup.equipment.get(id).name).join(", ")));
  }

  detail.append(el("h3", "Method"));
  const steps = el("ol", undefined, { class: "method" });
  for (const step of recipe.steps) {
    const item = el("li", step.text);
    const extras = [];
    if (step.temperature_c) extras.push(`${step.temperature_c}°C, ${step.temperature_c - 20}°C fan`); // a fan oven runs 20 degrees lower
    if (step.timer_minutes) extras.push(`${step.timer_minutes} min`);
    if (extras.length) item.append(el("span", ` (${extras.join("; ")})`, { class: "extra" }));
    steps.append(item);
  }
  detail.append(steps);

  if (recipe.tips.length) {
    detail.append(el("h3", "Tips"));
    const tips = el("ul");
    for (const tip of recipe.tips) tips.append(el("li", tip));
    detail.append(tips);
  }
  if (recipe.storage) detail.append(el("h3", "Storage"), el("p", recipe.storage));
}

// --- meal plans and the shopping list --------------------------------------

// Add up every ingredient a plan needs. Weights and volumes are summed in
// grams and millilitres through to_base; counts are summed per unit. A weight
// and a count of the same ingredient stay separate: they do not add up.
function shoppingList(plan) {
  const totals = new Map();
  for (const day of plan.days) {
    for (const meal of day.meals) {
      const recipe = lookup.recipe.get(meal.recipe);
      for (const item of recipe.ingredients) {
        if (item.amount === undefined || item.optional) continue; // "to taste" and optional extras are left off
        const unit = lookup.unit.get(item.unit);
        const kind = unit.kind === "count" ? unit.id : unit.kind;
        const key = `${item.ingredient}|${kind}`;
        const amount = unit.kind === "count" ? item.amount : item.amount * unit.to_base;
        const entry = totals.get(key) ?? { ingredient: lookup.ingredient.get(item.ingredient), unit: unit.kind === "count" ? unit : lookup.unit.get(unit.kind === "mass" ? "g" : "ml"), amount: 0 };
        entry.amount += amount;
        totals.set(key, entry);
      }
    }
  }
  const groups = new Map();
  for (const entry of totals.values()) {
    const aisle = lookup.aisle.get(entry.ingredient.aisle);
    if (!groups.has(aisle)) groups.set(aisle, []);
    groups.get(aisle).push(entry);
  }
  return [...groups.entries()].sort((a, b) => a[0].order - b[0].order);
}

function renderPlanList() {
  const list = $("plan-list");
  list.replaceChildren();
  for (const plan of data.meal_plans) {
    list.append(listButton(state.plan === plan.id, icon("ui-meal-plan"), plan.name, `${plan.days.length} days`,
      () => { state.plan = plan.id; renderPlanList(); renderPlan(); }));
  }
}

function renderPlan() {
  const detail = $("plan-detail");
  const plan = data.meal_plans.find((p) => p.id === state.plan);
  detail.replaceChildren();
  detail.append(el("h2", plan.name), el("p", plan.description, { class: "meta" }));

  const table = el("table");
  const head = el("tr");
  for (const title of ["Day", "Breakfast", "Lunch", "Dinner"]) head.append(el("th", title));
  table.append(head);
  for (const day of plan.days) {
    const row = el("tr");
    row.append(el("td", String(day.day)));
    for (const meal of ["breakfast", "lunch", "dinner"]) {
      const found = day.meals.find((m) => m.meal === meal);
      row.append(el("td", found ? lookup.recipe.get(found.recipe).name : "-"));
    }
    table.append(row);
  }
  detail.append(table);

  detail.append(el("h3", "Shopping list"), el("p", "Everything the plan needs, as written in each recipe, grouped by aisle. Seasoning and optional extras are left off.", { class: "meta" }));
  for (const [aisle, entries] of shoppingList(plan)) {
    const title = el("h3", undefined, { class: "aisle" });
    title.append(icon(`aisles-${aisle.id}`), aisle.name);
    detail.append(title);
    const list = el("ul", undefined, { "data-aisle": aisle.id });
    for (const entry of entries.sort((a, b) => a.ingredient.name.localeCompare(b.ingredient.name))) {
      list.append(el("li", amountAndName(entry.ingredient, entry.amount, entry.unit)));
    }
    detail.append(list);
  }
}

// --- start -----------------------------------------------------------------

function showTab(name) {
  for (const button of $("tabs").children) button.setAttribute("aria-pressed", String(button.dataset.tab === name));
  for (const id of ["recipes", "plans"]) $(id).hidden = id !== name;
}

async function start() {
  const [bundle, sprite] = await Promise.all([loadJson("data/recipes.json"), loadSvg("icons.svg")]);
  data = bundle;
  document.body.prepend(sprite);
  buildLookups();
  state.recipe = data.recipes[0].id;
  state.servings = data.recipes[0].servings;
  state.plan = data.meal_plans[0].id;

  for (const diet of data.diets.diets) $("diet").append(el("option", diet.name, { value: diet.id }));
  $("search").addEventListener("input", (event) => { state.search = event.target.value; renderRecipeList(); });
  $("diet").addEventListener("change", (event) => { state.diet = event.target.value; renderRecipeList(); });
  $("quick-only").addEventListener("change", (event) => { state.quickOnly = event.target.checked; renderRecipeList(); });
  for (const button of $("tabs").children) button.addEventListener("click", () => showTab(button.dataset.tab));

  renderCourses(); renderRecipeList(); renderRecipe();
  renderPlanList(); renderPlan();
}

start().catch((error) => {
  const box = $("error");
  box.hidden = false;
  box.textContent = `Could not load the assets (${error.message}). Run "make export PLATFORM=web CATEGORY=recipes" and copy build/web to the assets folder next to this page.`;
});
