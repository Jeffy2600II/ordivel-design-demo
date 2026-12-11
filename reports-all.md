# Ordivel — Consolidated Report (P0 → P1.3.0)

Plain-text version for automated readers. HTML versions are linked at the end.
Repo: https://github.com/Jeffy2600II/ordivel-design-demo (public)
Site: https://jeffy2600ii.github.io/ordivel-design-demo/

## Version map

| File | Bytes | MD5 | Role |
|---|---|---|---|
| Ordivel-v28-44.html | 558382 | 6fd8562cf76767440d1e22f38731ab93 | original, Tailwind Play CDN at runtime |
| Ordivel-v28-45.html | 909471 | 3930428a3a0a9e2aec99875e0e58f824 | P0, CDN compiled output embedded (has 268KB duplicated app CSS) |
| Ordivel-v28-47.html | 412337 | 51f4119619da3786967d5551523a1218 | CLI build, WRONG content path, broken |
| Ordivel-v28-48.html | 591588 | d76df7f498321c46a27c2e503df20f36 | same as 47, unminified, broken |
| Ordivel-v28-50.html | 599580 | d63411ee406dfb872ac34f6f16965d86 | CLI build with real app config, 0px regression |
| Ordivel-v28-51.html | 599811 | 7ceaabdaaefd7e29930b8b8c83f6d5a7 | P1.1 bounded momentum, APPROVED BASELINE |
| Ordivel-v28-56.html | 600642 | 5a3494303a3540837b9ca98d841188d6 | P1.2.1 partial detent 50% |
| Ordivel-v28-58.html | 601131 | cff27e1e7cc57b01c23658002445a216 | P1.2.2 bidirectional (failed real device) |
| Ordivel-v28-60.html | 601239 | 1dc75dfc8e9f8541b73a535fc1d570a4 | P1.2.3 geometry/overlay correction |

## P0 — remove runtime CSS compilation

Root cause of long tasks: Tailwind Play CDN compiles CSS in the browser on every new DOM.
Measured on the same environment (Chromium, 457x980, light): long task on sheet open 171ms -> none;
cumulative TaskDuration 0.20s -> 0.02s; RecalcStyleCount and LayoutCount unchanged (18 / 2).

## P0.1–P0.3 — coverage and CLI build

- Static scan: 248 class tokens, only 3 look like Tailwind utilities, 0 missing CSS.
- Runtime scan across 6 states: 83 classes, 0 of them runtime-only. The P0.2 hypothesis
  ("CLI misses dynamically generated classes") was therefore disproved by measurement.
- Real root cause of the first CLI failure: content path '../Ordivel-v28-44.html' run from
  work/p0build/ pointed to a non-existent file, so Tailwind scanned 0 files and purged
  layered rules. Second cause: the app declares its own theme through `tailwind.config = {...}`
  (custom colors bg/surface/ink/muted, rounded-t-sheet, max-w-col, ease-out-expo, preflight:false)
  which the CLI build did not receive.
- Fixing both produced v28-50 with 0px difference on all tested states.
- Build command: `npx tailwindcss@3.4.17 -c tw.real.cfg.js -i src/input.css -o dist/tw.real.css`
  run in work/p0build. Two consecutive builds give md5 49e02fb641324dd5c1fe65538a2c421e.

## P0.4–P0.6 — certification

Chromium 457 and 820: Today, Sheet open, Sheet closed, Form, Dropdown = 0px. Toast 0-11px and
Calendar 6-14px differences are transient animation frames, not styling. Firefox 155.0: same
results. Dialogs verified 0px: logout confirm, What's New (400x333), Rename Chat (328x195).
Existing console error `tailwind is not defined` exists in v28-45 too: the app assigns
`tailwind.config={...}` in its own 837-character script block; the CDN global is gone.

## P1.0 — motion audit

Single primitive `attachGesture(el,cfg)`; constants `G={SLOP:8,FLING:.55,RATIO:.35,STALE_MS:80}`;
EMA velocity `v=.6v+.4*(dd/dt)`. No momentum projection, no snap points, no elastic resistance,
no `transitionend` listeners (28 setTimeout instead), 21 `prefers-reduced-motion` blocks.

## P1.1 — bounded momentum (approved)

Added `PROJECT_K:160, MAX_PROJECT:.5, MIN_FLOOR:.12` and projected distance
`clamp(delta + max(0,v)*160, 0, size*0.5)`. Sheet and Drawer verified at 457/820 with mouse
simulation only; reverse movement cancels dismissal.

## P1.2.x — snap points

Detent engine added as configurable normalized positions; sheet detents wired. Partial is
currently derived from sheet content height, so with 403px content and a 980/1180 viewport the
partial detent collapses to 0 (= expanded). Real-device testing reported scroll and overlay
defects, which led to P1.3.0.

## P1.3.0 — architecture audit (no code changed)

Verified root causes:
1. Five or more overlapping `.ev-sheet` CSS blocks declare contradictory overflow/height/
   transition values (`overflow:hidden!important` vs `overflow:visible!important`).
2. `blocked` (scroll-vs-drag decision) is computed once in `begin()` and never re-evaluated
   during the gesture, so scroll-to-drag handoff cannot happen mid-gesture.
3. Coordinate mismatch: `delta` is relative to gesture start while detents are absolute
   translateY values; `sheetOrigin` is the patch that bridges them and it is fragile.
4. Four writers of the sheet transform: `sheetSet`, `onMove`, `popLayer` (clears), and the CSS
   rule `[data-open="true"]`.
5. Contradictory state observed: `data-detent="partial"` while physically expanded.
6. Overlay opacity is written inline by `sheetSet` while a binary CSS rule
   `[data-open="true"]{opacity:1}` also exists.

Proposed: one controller with a single authoritative `pos` in px, a seven-state machine,
detents computed as `min(h, vh*ratio)` with ResizeObserver and visualViewport awareness,
scroll handoff decided from live `scrollTop` every frame, a dedicated drag handle, and the
overlay derived from `pos` with a single writer.

Unverified hypotheses: safe-area insets may overlap the partial position; `closeTop()` closes
through `history.back()` asynchronously, so a stale callback may overwrite a newer state.

## Limitations

All automated tests used mouse simulation on Chromium (and Firefox for P0.4). No physical
touch-device validation was performed by the agent. Integration credits are exhausted, so
reports are published to GitHub Pages and raw.githubusercontent.com only.

## HTML report links

- P0 final: https://jeffy2600ii.github.io/ordivel-design-demo/p0-final.html
- P0.2 root cause: https://jeffy2600ii.github.io/ordivel-design-demo/p02-root-cause-report.html
- P0.3 dynamic CSS: https://jeffy2600ii.github.io/ordivel-design-demo/p03-dynamic-css-report.html
- P0.4 certification: https://jeffy2600ii.github.io/ordivel-design-demo/p04-final-certification.html
- P0.5 dialog: https://jeffy2600ii.github.io/ordivel-design-demo/p05-dialog-validation.html
- P0.6 validation: https://jeffy2600ii.github.io/ordivel-design-demo/p06-validation-report.html
- P1.0 motion audit: https://jeffy2600ii.github.io/ordivel-design-demo/p10-motion-audit.html
- P1.1 momentum: https://jeffy2600ii.github.io/ordivel-design-demo/p11-momentum-report.html
- P1.1.1 validation: https://jeffy2600ii.github.io/ordivel-design-demo/p111-momentum-validation.html
- P1.1.2 drawer: https://jeffy2600ii.github.io/ordivel-design-demo/p112-drawer-validation.html
- P1.2 snap points: https://jeffy2600ii.github.io/ordivel-design-demo/p12-snap-points.html
- P1.2.1 three state: https://jeffy2600ii.github.io/ordivel-design-demo/p121-three-state.html
- P1.2.2 bidirectional: https://jeffy2600ii.github.io/ordivel-design-demo/p122-bidirectional.html
- P1.2.3 geometry: https://jeffy2600ii.github.io/ordivel-design-demo/p123-geometry.html
- P1.3.0 architecture: https://jeffy2600ii.github.io/ordivel-design-demo/p130-sheet-architecture.html
