# P0.1 Build Pipeline Specification (Ordivel HTML demo)

## Findings that shape the design
- The demo uses 248 class tokens; only 3 look like Tailwind utilities, and 0 lack CSS.
- Tailwind Play CDN output cannot be sliced safely: the block it injects re-emits the app's own CSS (1,954 `.ev-` selectors, 276,816 bytes total). A prefix slice (v28-46, 8,320 bytes) broke rendering: mean RGB 191 vs 243 and the nav bar disappeared. v28-46 was discarded and never published.

## Target pipeline
1. Source of truth: `src/app.css` (app design system) + `src/utilities.css` (generated) + `src/app.js` + `src/index.html`.
2. `npm run css` -> Tailwind CLI 3.4.17 with `content: ["./src/**/*.{html,js}"]` and a `safelist` for classes built in JS.
3. `npm run check` -> `python3 p01/check-coverage.py dist/index.html`; must exit 0. Wire it as a CI gate so a missing utility fails the build.
4. `npm run release` -> inline `app.css` + `utilities.css` + `app.js` into a single `Ordivel-vXX.html` for deploy.
5. Cache: in development serve separate files (CSS/JS cacheable independently); in release keep the single file but append a content hash to the filename so Pages/CDN cache busts cleanly.

## Why not keep the Play CDN
Measured: with CDN a 124-171ms long task fires on every DOM insertion; without it, no long task and TaskDuration drops 150.9 -> 6.0ms.
