# Web

Works with plain HTML and JavaScript or any framework. Nothing needs a build
step: the data is JSON and the artwork is SVG.

## 1. Export

```
make export PLATFORM=web
```

```
build/web/
  data/fitness.json        the whole category
  data/muscle-map.json     the body maps as path data (only needed for canvas drawing)
  icons.svg                every icon as a <symbol>
  svg/icons/...            the same icons as separate files
  svg/muscle-map/          front.svg and back.svg
  svg/illustrations/ svg/badges/ svg/app-icon/
  NOTICES.md
```

Copy the folder into your site's static files.

## 2. Run the example

[web/example/](web/example/) is a small exercise browser: search, filter by
muscle group and by home-friendly equipment, see the worked muscles
highlighted, read a workout.

```
python3 scripts/export.py --platform web --out platforms/web/example/assets
python3 -m http.server --directory platforms/web/example
```

Then open http://localhost:8000. It has to be served: browsers block `fetch`
from `file://` pages. Add `--body male --photos --languages hi,es` to the
export to see the anatomical map, photos and translated steps (run
`make fetch` first for the last two).

## 3. Load the data

```js
const data = await (await fetch("assets/data/fitness.json")).json();
const exercises = data.exercises;                // 142 items
const muscles = new Map(data.muscles.muscles.map((m) => [m.id, m]));
```

The file is about 170 KB (33 KB gzipped), so loading it once at start-up is
fine. With a bundler you can `import data from "./assets/data/fitness.json"`.

## 4. Icons

Inline the sprite once, then reference symbols by `<group>-<name>`:

```html
<svg class="icon" aria-hidden="true"><use href="#equipment-dumbbell"></use></svg>
```

```css
.icon { width: 24px; height: 24px; }   /* takes the text colour */
```

Icons are decorative next to a label, so hide them from screen readers with
`aria-hidden="true"`. An icon-only button needs an `aria-label`.

In React, Vue or Svelte the individual files in `svg/icons/` work with your
bundler's SVG-as-component plugin. Because they use `currentColor`, they need
no colour props.

## 5. Muscle map

Fetch the SVG, put it in the page, and add `active` to the groups you want
highlighted. Each muscle is `<g id="<muscle id>" class="muscle">`.

```js
const text = await (await fetch("assets/svg/muscle-map/front.svg")).text();
const svg = new DOMParser().parseFromString(text, "image/svg+xml").documentElement;
for (const id of exercise.primary_muscles) {
  svg.querySelector(`[id="${id}"]`)?.classList.add("active");
}
container.replaceChildren(document.importNode(svg, true));
```

An `<img>` will show the map but cannot highlight anything, because the page's
scripts and styles do not reach inside it. The colours live in the `<style>`
block of the SVG: override `.muscle` and `.muscle.active` in your own CSS to
restyle it, for dark mode for example.

Use `muscle.views` to decide which map to show: a muscle listed only under
`back` will not be found in `front.svg`.

## 6. Badges, illustrations, photos

These are finished images, so `<img src="assets/svg/badges/first-workout.svg">`
is enough. A badge file is named after its achievement id. Photos, when
exported, are listed on each exercise as paths relative to the export folder.

## 7. Movement without GIFs

There are no exercise GIFs or videos in this kit. The animated GIFs that
other open projects show belong to a stock-media company and are not licensed
for reuse. What `--photos` gives you is two public-domain photos per linked
exercise: the start and the end of the movement. Fading between them every
second or so reads as motion and costs nothing extra to download.

The example does this in `photoLoop()` in
[web/example/app.js](web/example/app.js): two stacked `<img>` elements, a
timer that swaps which one is visible, a CSS opacity transition, and a Pause
button. For people who have asked their system for reduced motion it shows
both photos side by side and starts no timer. Keep both of those: a loop that
cannot be stopped is an accessibility failure.

The same idea carries to every platform: show `photos[0]`, cross-fade to
`photos[1]`, repeat, and offer a way to pause.

## Checklist

- Insert exercise text with `textContent`, not `innerHTML`.
- Give the map an accessible name and list the highlighted muscles in text
  as well: colour alone does not reach everyone.
- Serve JSON and SVG with compression. Both shrink to about a fifth.
- If you used `--body` or `--languages`, show `NOTICES.md` on your
  acknowledgements page.
