# Ship record — Kardashev 2.0 Tech Tree, deepened tree in Civ III layout

Shipped: EE 1450, 2026-11-29. This record is the authorization and
provenance trail for the ship that replaced the live 46-node v1 page
with the deepened 232-node tree, reorganized as a Civilization III
science-advisor (F6) layout: one panel per era, technology tiles
flowing left → right by dependency depth, rows barycenter-ordered so
related tiles sit adjacent, prerequisite arrows drawn tile → tile
inside each panel, and cross-era prerequisites carried as edge
markers on the tiles.

## Authorizing statements (Will Prime, main chat, verbatim)

1. Direction ratification (2026-11-29 01:00 CST):
   "232-node is the right direction."
   — This is the ruling the EE 972 freeze waited on (satisfaction /
   direction). The guarded ship.sh's `--ruling-received` condition is
   met by this statement; this ship followed ship.sh's sequence with
   updated hashes (below) rather than its frozen page hash, because
   the layout reorganization and the seed decision postdate the freeze.
2. Layout direction (2026-11-29 01:00 CST):
   "make sure it's organized like a Civ III tech tree with related tiles"
3. Seed decision (2026-11-29 01:04 CST):
   "Pick 2 kilowatts as the 2027 baseline."
   — Resolves workshop Q2, by Will Prime, at 2 kW.

## The artifact

- Predecessor (frozen, EE 972): tree.json sha256
  b8406ab2280b521d4d30aaeb83ad0390edd6f2ae83450f2512983ae83ca2cba5
  (snapshot preserved as tree-frozen-b8406ab2280b.json in the working
  tree; the freeze rule N13 is honored by this record: change named,
  predecessor named, successor re-validated).
- Successor (shipped): tree.json sha256
  d6553d63eaa72303b912400a442c781cbab416b7b6e9275bba69682af60f19c2
- The successor differs from the freeze ONLY in `power_model`
  (apply_seed.py): exocortex seed 4,000 W → 2,000 W; seed basis
  rewritten to record the decision; checkpoints recomputed at the
  same audit years (2037 ≈0.3 MW; 2083 K 0.95; 2106 K 1.45; 10²⁶ W
  crossed ~2131 on the unaided curve); the swarm 2085 anchor
  recomputed to the curve's value there (7.886×10¹⁵ W — the anchor is
  defined as continuity with the Exocortex curve); swarm basis text
  updated with the recomputed numbers (unaided curve crosses
  3.828×10²⁶ W at ~2134; the 2130 endpoint rides the swarm schedule's
  percentage anchors, which do not depend on the seed). The graph —
  nodes, prereqs, coords, eras, endpoint, reading order — is verified
  identical to the freeze.
- Page: index.html sha256
  edd242dd349820d7d43526a79858c9a6d5700d8fd5312fb6abbbdaa2a0701a8c
  built by build_civ.py from the successor tree + layout.json
  (layout_civ.py: 50 tiles, 48 in-era edges drawn, 45 cross-era edges
  as tile markers; layout validated — every anchor placed once, no
  shared cell, every edge classified).
- LOGIC.md updated for the seed (§5, and Q2 marked resolved in §10);
  ENDPOINT.md ships as staged at the freeze.

## Validator state (named, not smoothed)

check_tree.py over the successor: R1–R9, R11–R13 GREEN. R10 has
exactly three violations, all created by the directed seed change —
three printed node power claims now exceed the halved Exocortex
curve at their end years:

- solar-hyperscaler: claims 4.000e+04 W (exocortex) by 2032; curve
  reaches 2.437e+04 W.
- orbital-solar-1: claims 8.000e+08 W (exocortex) by 2052; curve
  reaches 5.373e+08 W.
- dyson-first: claims 1.000e+16 W (swarm) by 2085; curve reaches
  7.886e+15 W.

No node claim was edited to hide this. Reconciling the three claims
(lower the claim, extend the window, or re-curve the node) is a data
decision for Will / the workshop.

## Claims

- Compatibility suite (test_claims_v2.py, scratch port/data, successor
  tree): ALL PASS — original-46 id, persistence anchor id, and
  workshop sub id accepted; invalid submissions 400; persistence
  across restart verified.
- F10: the production store ~/tech-tree-data/claims.json on awsbox
  did not exist at ship time (empty store, service returns
  {"claims": []}). The workshop's tester claim exists ONLY in the
  working tree's test-data/claims.json (scratch); no test claim is in
  production data or in the shipped rendering.
- Public claims leg: unchanged from before this ship and still
  blocked on Will's nginx step — GET
  https://singularitywatch.org/tech-tree/api/claims returns the
  homepage HTML (no `/tech-tree/api/` proxy block in the awsbox nginx
  vhost), so the page's claims fetch reports the service unreachable
  and shows claims as stored-but-not-rendered, exactly as the v1 page
  behaved. The on-box service (127.0.0.1:8919) is active and was
  restarted at deploy to load the 232 node ids.

## Synthesis ship — best of both worlds (EE 1531, 2026-11-29)

Authorizing statements (Will Prime, verbatim): "the 2D Civ3 style
projection is sufficient - we can always use a scroll space explorer
later" (10:28 CST, closing the 9D-native interface requirement) and
"synthesize and enhance - best of both worlds" (10:30 CST).

A regression scare preceded this ship: a text-extraction view of the
live page showed only the 1D projection, and a diagnosis was run.
Verdict: NO regression — the live bytes were byte-identical to this
record's shipped page (sha256 edd242dd…, mtime = the deploy instant,
awsbox checkout HEAD at 7dcec49, reflog clean). The extraction
instrument drops the tile grids and footer; that artifact caused the
alarm. Verification of this ship is therefore by raw-byte fetch,
never by text extraction.

Defect found in the EE 1450 ship while building this pass (named, not
smoothed): build_civ.py never substituted the __PAGE_JS__ placeholder
into the template, so the shipped page's script block ended at the
literal placeholder. Evidence in the shipped bytes: 0 occurrences of
addEventListener, 0 of fetch(, placeholder present at line 787 after
the DATA/EDGES_IN assignments. Consequence: on the live page the era
tabs never switched, no arrows were drawn, the drawer never opened,
claims never loaded, and the jump box was dead — the page rendered
fully static (all five era panels stacked, full 1D scroll, working
anchor links from scroll entries to tiles). The EE 1450 verification
checked the arrows at HTML/JS-source level and named the browser leg
as unexercised; this is the defect that leg would have caught. This
pass restores the substitution, so the designed interactivity runs
for the first time; the static rendering is byte-preserved (panels,
endpoint, and spine regions verified identical to the shipped page
after removing the one intended tile insertion), so no no-JS reader
loses anything.

What the synthesis adds (presentation only — tree.json untouched,
sha256 d6553d63…; layout.json untouched):
- Cross-links both ways: each tile carries "Read in the scroll ↓";
  the detail drawer (anchor and every sub row) carries the same jump;
  the target scroll entry is scrolled to and flash-highlighted. Each
  scroll entry carries "Show on tree ▸", which turns the era page and
  selects the tile (subs land on their anchor's tile and open its
  decomposition at that sub).
- Scroll structure: entries keep the tree's exact reading order
  (verified) — subs are NOT regrouped, because reading order is frozen
  data semantics; nesting is expressed by indentation, a "↳ beneath
  <anchor>" tag linking to the anchor's entry, and each anchor entry
  listing its steps-beneath as links to their entries (47 anchors
  carry 182 subs this way).
- One search box filters/highlights both views: tiles dim/highlight
  in place (layout and arrows undisturbed), scroll entries filter;
  searching switches the tree to All eras so matches are visible.
- Deep links: #node-<id> (as before) and #line-<id> (new).
- Footer stamp updated to the build EE; the "Civ III layout · EE"
  stamp format is unchanged.

Local verification (pre-deploy): tiles 50, era panels 5, scroll
entries 232 in exact reading order, every node's criterion present
exactly once, sub entries 182, DATA JSON byte-identical to the
shipped page's, no duplicate ids, page JS passes node --check.
New page: index.html sha256
0d1b09b29ef638d1770628c994336019d42f9a85fa80f5d8d84e41a06f768395
(494,180 chars). Tree hash unchanged; deploy runs the EE 1450
mechanics (deploy-civ.sh, tree sha + new page sha).

Landed: commit dcd2613c656fde2d686bdb58440c0c76066313b1 on
wbic16/singularity-watch@exo (parent 7dcec49, fast-forward push from
the hub checkout of record ~/sw-techtree; files: tech-tree/index.html,
tech-tree/build_civ.py, tech-tree/SHIP-RECORD.md). Deployed to awsbox
by the EE 1450 mechanics: /source/singularity-watch fast-forwarded
7dcec49 → dcd2613, on-box hashes verified (page 0d1b09b2…, tree
d6553d63…), claims service restarted (production store still absent —
empty store, F10 clean). Public claims leg unchanged: still awaiting
Will's nginx /tech-tree/api/ proxy step; the page reports the service
unreachable exactly as before.

External verification (raw bytes, fetched from aletheia-core — NOT
text extraction): https://singularitywatch.org/tech-tree/ returns
496,772 bytes with sha256
0d1b09b29ef638d1770628c994336019d42f9a85fa80f5d8d84e41a06f768395
— byte-identical to the built artifact. Markers
in the raw bytes: 50 tiles, 5 era panels, 232 scroll entries with
line ids, 234 data-showtree, 51 data-scrolljump, __PAGE_JS__ 0,
addEventListener 19, footer "Civ III layout · EE 1531", spine
"Seed: 2,000 W in 2027". One leg remains unexercised, named plainly:
no executed browser session has yet run the restored JS (arrows
drawing, drawer, claims rendering) — the code is syntax-checked and
its static hooks verified, the same evidence class the EE 1450 ship
recorded for its arrows, plus the substitution fix that ship lacked.

## Viewport ship — 2D zoom / pan (EE 1546, 2026-11-29)

Authorizing statement (Will Prime, main chat, verbatim, 2026-11-29
12:15 CST): "this is improving, but it still falls short - needs 2D
zoom / pan for a viewport into the singularity's plan".

What changed (presentation only — tree.json sha256 d6553d63… and
layout.json placement untouched):

- Each era panel is now a viewport: a clipped frame holding ONE world
  layer (the tile stage AND the arrow SVG), moved by a single CSS
  transform (translate + scale), so tiles and arrows stay in register
  at every zoom. Each era keeps its own camera; the All-eras tab shows
  the five viewports stacked, per-era arrangement preserved.
- Uniform tile cells: tiles are now 248×456px (TILE_H estimated per
  tile at build time from content — name/unlocks/chips/cross-chips —
  and the build asserts every tile's estimate fits its cell). A tile's
  world rectangle is therefore a pure function of the layout data:
  x = 10 + (col−1)·312, y = 10 + (row−1)·490. Era world sizes:
  era-1 1204×2926, era-2 1204×2436, era-3 892×2436, era-4 892×1946,
  era-5 1204×1456.
- Arrows are drawn ONCE, in world coordinates computed from that
  derivation — the live-DOM measurement (getBoundingClientRect) the
  earlier passes used is gone, so arrows are correct at every zoom by
  construction and hidden panels draw correctly too. Stroke widths
  are compensated per camera (--sw / --swh custom properties =
  1.6/scale, 2.6/scale; arrowheads are sized in stroke-width units
  and follow), so lines hold a constant screen width instead of
  ballooning.
- Interactions: drag to pan (mouse + touch, tracked on window so a
  plain tile click keeps its target; a real drag suppresses the
  click it started on), wheel zooms toward the cursor, pinch zooms
  on touch, on-screen + / − / Fit / 1:1 controls per panel, keyboard
  on a focused viewport (arrows pan, +/− zoom, 0 resets — labelled in
  the on-panel hint). Zoom limits 0.1×–2.5×; pan is clamped so at
  least 100px of the plane always stays reachable — the plane cannot
  be lost. First open of an era fits the whole era; switching eras
  restores that era's camera.
- Selection drives the camera: "Show on tree ▸", cross-era chips,
  the jump box, name links, and #node- deep links center the selected
  tile in its era's viewport (raising the scale to 0.6 when jumping
  from further out). Search dim/highlight, the drawer, and claim
  forms work unchanged inside the viewport model.
- Static leg preserved: the viewport behavior is gated on a .vp-live
  class the page script adds per panel as it initializes it. Without
  JS (or if init fails for a panel) that panel renders as the plain
  static grid — tiles uniform-height now, otherwise the same bytes a
  no-JS reader saw before. The 1D scroll is untouched.

Placeholder check (the EE 1450 lesson, now enforced in the builder):
build_civ.py asserts after substitution that none of its 15 template
tokens survive into the output, that addEventListener occurs ≥10
times, and that tile/viewport counts are exact. This build: all
tokens substituted (__PAGE_JS__ 0 in output), addEventListener 27.

Local verification (pre-deploy): node --check on the extracted page
script passes. Static geometry proof over the built bytes: every
tile's inline grid-column/grid-row equals the LAYOUT data the JS
uses; every tile rectangle lies inside its era's world; stage and
SVG sizes equal the WORLD data; all 48 in-era edges run left→right
in world coordinates. Camera simulation in node (the page's own
fit/zoom/clamp/focus functions over stub viewports): era-1 fit
frames the whole world (s=0.234, inside the frame); zoom toward a
point keeps that world point fixed on screen (drift 0); pan clamps
keep ≥100px of the plane reachable; focusTile centers the target
tile exactly at the viewport center and raises scale 0.24 → 0.6.

New page: index.html sha256
726a001cb0c123dfcdc063dc92e5613867f2286ebc74d304d37079ff8c2ccd9d
(511,335 chars; 513,989 bytes on the wire — multibyte UTF-8).

Landed: commit f34792576bfcfcdb89b939032bb572e39537cf51 on
wbic16/singularity-watch@exo (parent 39b9290 — an Emise-font merge
had advanced exo since the synthesis ship; fast-forward push from
the hub checkout of record ~/sw-techtree; files:
tech-tree/index.html, tech-tree/build_civ.py,
tech-tree/SHIP-RECORD.md). Deployed by the EE 1450 mechanics:
awsbox /source/singularity-watch fast-forwarded dcd2613 → f347925,
on-box hashes verified (page 726a001c…, tree d6553d63…), claims
service restarted (production store still absent — F10 clean).
Public claims leg unchanged: still awaiting Will's nginx
/tech-tree/api/ proxy step.

External verification (raw bytes, fetched from aletheia-core):
https://singularitywatch.org/tech-tree/ returns 513,989 bytes with
sha256 726a001cb0c123dfcdc063dc92e5613867f2286ebc74d304d37079ff8c2ccd9d
— byte-identical to the built artifact. Markers in the raw bytes:
50 tiles, 5 era panels, 5 viewports, 5 world layers, 20 viewport
control buttons, 232 scroll entries, 234 data-showtree,
51 data-scrolljump, __PAGE_JS__ 0, addEventListener 27, footer
"Civ III layout · EE 1546". Remaining leg, named plainly: the live
pan/zoom interaction itself is exercised by a coordinator-run
browser session after this deploy; this record's evidence is
raw-byte identity + the node camera simulation above, not an
executed browser pass.

## Single-plane ship — all eras, one view, bands of equivalent complexity (EE 1548, 2026-11-29)

Direction (Will, 2026-11-29 12:24 CST, verbatim): "too tall - flow all
eras into one view that tracks left to right in bands of equivalent
complexity". The five stacked era viewports of the EE 1546 ship are
replaced by ONE viewport over ONE world plane.

Layout (layout_plane.py, new; layout.json regenerated): columns are
dependency depth over the FULL anchor graph (longest path, sub
prereqs mapped to their parent anchor) — one shared depth scale,
0..13, for the whole tree. A note on the reading of the direction:
the bands of equivalent complexity are the depth columns — every
tile in a column sits at the same dependency depth, the same
complexity stratum, whatever era it belongs to. (The alternative
reading — eras as horizontal lanes — was measured and rejected on
the direction's own terms: five era lanes at the tile size the
content needs come to 4324x~7900, taller than the stacked worlds
they replace; the depth-band plane is 4324x2392, wide and
comparatively short, and it is the reading under which the plan
itself "tracks left to right" through bands of increasing
complexity.) Eras flow across the bands — their depth ranges overlap
(era-1: depths 0-3, era-2: 2-5, era-3: 5-7, era-4: 8-10, era-5:
10-13) — and stay readable as: an era chip on every tile, era range
bars in the plane's axis strip, and era jump buttons that fly the
camera to the era's tile centroid (at scale >= 0.55). Rows within a
column are barycenter-ordered against ALL prerequisite neighbours.
The per-era placement of layout_civ.py is superseded by this
direction, not silently: it is preserved in git history and in
layout-per-era-ee1546.json in the working tree.

Plane: world 4324x2392 (was: five worlds, era-1 alone 1204x2926).
Tiles are uniform 248x304 cells — the cross-era tile chips retire
(every edge is drawn now), which shrank the worst tile's estimated
content height to ~287px (builder asserts every tile fits its cell).
Tiles sit at absolute world coordinates, a pure function of
layout.json. Arrows: ALL 93 anchor prerequisite edges drawn in world
coordinates (48 in-era at full strength, 45 cross-era fainter,
class "cross"); depth strictly increases along every edge, so every
arrow runs left->right (proven over the built bytes). The drawer's
Depends-on / Required-by links keep the cross-era information the
retired chips carried. Camera: the EE 1546 model carried over —
one camera, drag/wheel/pinch/buttons/keyboard, stroke compensation,
pan clamp; Fit frames the whole plan; focusTile centers selections;
"Show on tree", search jumps, and #node- deep links drive the one
camera. Static leg preserved: without JS the plane renders as one
wide readable grid (the page may scroll horizontally), gated on
.vp-live exactly as before. Data untouched: tree.json sha256
d6553d63eaa72303b912400a442c781cbab416b7b6e9275bba69682af60f19c2.

Acceptance fixtures F1-F5 (coordinator's live browser pass over the
OUTGOING stacked build, 2026-11-29 12:23-12:29 CST; the machinery
carries into this build, so the defects must not):
- F1 first-load init: initialization is now DOMContentLoaded-
  disciplined with a window-load safety net and an idempotent
  buildViewport; the builder asserts all three in the shipped
  bytes (DOMContentLoaded, addEventListener('load', "if (vp)
  return"). The outgoing cause was undetermined from the page;
  this build removes the race class rather than a diagnosed line.
- F2 Fit framing: at a 1400x700 frame the fitted plane fills 88.3%
  of the width and 97.7% of the height (outgoing Era I fit used
  ~20% of the width). Trade-off, stated: at full-plan fit the tiles
  render ~71x87px — an overview/map scale, headings not legible;
  era jumps (>= 0.55) and 1:1 are the legible scales. Verified by
  simulation of the page's own fit function.
- F3 drag text selection: user-select:none on the world layer
  (asserted in the shipped bytes); tile click unaffected.
- F4 1:1 semantics, exact and documented in the hint and the
  button's label: full size, centered on the first tile (the
  depth-0 foundation anchor). Keyboard 0 now fits the whole plan.
- F5 focus centering: focusTile centers on BOTH axes and lands
  instantly (no CSS transition on selection jumps), so the landed
  state is the centered state. Proven by simulation of the page's
  own functions in a short 1200x420 frame for extreme-row tiles:
  centers land exactly on the frame center.
Passed-on-the-outgoing-build behaviours were preserved by
construction and re-verified statically: zoom buttons enlarge with
arrows attached (one world layer, one transform), drag moves tiles
+ arrows as one plane clipped by the frame, tile click opens the
detail drawer, Show-on-tree / deep links / highlights drive the
camera. Wheel/pinch zoom remains unverified in a real client (the
browser harness has no wheel/pinch action) — the coordinator's
browser pass over THIS build is the remaining leg, as before.

Local verification (pre-deploy): node --check on the extracted page
script passes. Static geometry proof over the built bytes: every
tile's inline left/top equals layout.json; every tile rect inside
the world; stage and SVG sizes equal the WORLD data; all 93 edges
in the page's own EDGES JSON run strictly left->right; every tile's
layout era equals its tree era. Camera simulation in node (the
page's own functions extracted from the built bytes): fit frames
the whole plan (s=0.2860 at 1400x700); zoom toward a point keeps
that world point fixed (drift 0); focusTile centers extreme tiles
exactly at two frame sizes; era-5 centroid jump centers exactly;
1:1 lands at s=1 with the first tile centered; pan clamps hold.
Placeholder check: builder asserts none of its 15 template tokens
survive; this build: __PAGE_JS__ 0, addEventListener 29.

New page: index.html sha256
d7bd2437011677fdfd410ca8fa47d016043bc17da1b1389c03ddea332345a6a9
(504,494 chars; 506,943 bytes on the wire — multibyte UTF-8).

Landed: build commit 69802459410305eefb71d30171ea777b6ffdc7e9 and
fixture commit a4d1e18b5634306e94e08dcbb6329624c4857758 on
wbic16/singularity-watch@exo (parent 77e1147; fast-forward pushes
from the hub checkout of record ~/sw-techtree; files:
tech-tree/index.html, tech-tree/build_civ.py, tech-tree/layout.json,
tech-tree/layout_plane.py). Deployed by the EE 1450 mechanics:
awsbox /source/singularity-watch fast-forwarded f347925 -> a4d1e18,
on-box hashes verified (page d7bd2437..., tree d6553d63...), claims
service restarted (production store still absent — F10 clean).
Public claims leg unchanged: still awaiting Will's nginx
/tech-tree/api/ proxy step; R10's three node power claims remain
Will's data call.

External verification (raw bytes, fetched from aletheia-core):
https://singularitywatch.org/tech-tree/ returns 506,943 bytes with
sha256 d7bd2437011677fdfd410ca8fa47d016043bc17da1b1389c03ddea332345a6a9
— byte-identical to the built artifact. Markers in the raw bytes:
50 tiles, 0 era panels, 1 plane viewport, 7 band shades, 5 era
range bars, 232 scroll entries, 234 data-showtree, __PAGE_JS__ 0,
addEventListener 29, footer "One-plane layout · EE 1548", spine
"Seed: 2,000 W in 2027".

## Era-frame fix ship — FIX-1 / FIX-2 (EE 1550, 2026-11-29)

Source: the coordinator's live browser pass over the EE 1548
single-plane build (2026-11-29 12:36–12:42 CST, real Chrome). Five
fixtures PASSED in the real client: first-load init, Fit framing,
drag without text selection, 1:1 semantics, Show-on-tree two-axis
centering. Two residual defects were observed; both are treated
here as acceptance fixtures.

FIX-1 — era jump clips the top row. Observed: clicking "Era III ·
2042–2070" flew the camera to Era III at legible scale, but the
settled view clipped the era's TOP ROW at the viewport's top edge —
headings cut off, only lower halves visible. Root cause, in the
EE 1548 jumpToEra: the camera centered on the tiles' CENTROID
(WORLD.eras cx/cy, the mean of tile centers) at scale
max(camera, 0.55), and two errors compound. (a) The centroid is not
the extent's center: Era III's centroid (cy 838) sits 56 world
units above its tile extent's center (894), biasing the view up.
(b) The scale never asked whether the extent fits the frame: Era
III's tile extent is 872x1640 world units, and 1640 x 0.55 = 902
screen px against a frame at most 760px tall. Reproduced
arithmetically from the layout data: at frame height 760 the old
math lands the extent's top at screen y = -40.4 (at 700: -70.4),
with a tile 167px tall on screen — the top row's headings are
exactly what goes. Fix: an era jump now FRAMES its era. ERA_RECT —
each era's tile bounding box, computed in-page from LAYOUT, a pure
function of the layout data like tile rectangles — feeds
frameRect(): scale = the min over both axes of (frame - 2x28px
padding) / extent, capped at 1:1 (framing shows the whole extent;
it never magnifies past full size), centered on the extent's
center. focusTile's centering was already correct and is untouched.

FIX-2 — era button active state goes stale. Observed: after 1:1
(which centers on an Era I tile) the Era III button stayed lit
orange; the same staleness after a Show-on-tree jump to a tile of
a different era. Root cause: markNav was called only by jumpToEra
and the Fit tab — the 1:1 handler and selectNode's camera move
never touched the highlight. Fix, with the semantics stated: the
.eratab highlight names the camera's current TARGETED subject, and
every targeted camera move sets it — an era jump lights that era;
a whole-plan fit (the Fit tab, the viewport Fit button, keyboard
0) lights the Fit tab; 1:1 lights the first tile's era; a focus
jump (Show on tree, drawer name links, the jump box, #node- deep
links — all through selectNode's scroll path) lights the focused
tile's era, via the new markEra(). Free drag/wheel/zoom do not
retarget the subject and leave the highlight standing.

Evidence class: the defects are browser-observed (the
coordinator's pass above). The fixes are proven by simulation of
the page's own functions extracted from the built bytes
(sim-fix-check.js, kept in the working tree) plus builder
assertions in the shipped bytes; the coordinator's browser re-pass
over THIS build is the closing leg, as with EE 1548.
- FIX-1, simulation: all 5 eras x 4 frame sizes (1400x700,
  1512x760, 1200x420, 900x500) — every era's full extent lands
  inside the frame with >= 28px padding on every side (the binding
  axis's margin is exactly 28.0), scale <= 1 throughout (Era III
  at 1400x700: s = 0.393; at 1512x760: s = 0.429).
- No regressions, simulation: F2 fit fill unchanged (s = 0.2860,
  88.3% x 97.7% of a 1400x700 frame); F5 focusTile centers an
  extreme-row tile exactly (600.0, 210.0 in a 1200x420 frame);
  zoom-at-point drift 0.
- FIX-2, simulation of the exact call sequences the handlers make:
  era jump lights era-3 only; the 1:1 sequence lights era-1 only
  (Era III dark) at s = 1; the focus-jump call lights the focused
  tile's era; markNav(null) clears.
- Builder assertions in the shipped bytes: "function frameRect"
  present, ERA_RECT present, "centerOn(E.cx, E.cy" absent,
  "Math.max(vp.cam.s, 0.55)" absent, "markEra(n.era)" present,
  "markEra(LAYOUT[FIRST_TILE].era)" present; placeholder discipline
  unchanged (__PAGE_JS__ 0, addEventListener 29); the extracted
  page script passes node --check. One assertion was refined in
  this pass: the era-button count now matches on the button markup
  ('class="eratab" data-era-jump=') because markEra's selector also
  names the attribute — a bare count would over-count.

Data untouched: tree.json sha256 d6553d63...; layout.json sha256
2587caa3... — placement and the 4324x2392 world are unchanged; the
fix reads the layout, it does not move it.

New page: index.html sha256
f80f16553345e51ea1e113c86970edcaeea2bd622b611967b2100de554c75175
(506,807 chars; 509,268 bytes on the wire).

Landed: commit 54e982691e7bf8bd0e07642759c6693e7fdb2352 on
wbic16/singularity-watch@exo (parent e012ad9, fast-forward push
from the hub checkout of record ~/sw-techtree; files:
tech-tree/index.html, tech-tree/build_civ.py). Deployed by the
EE 1450 mechanics: awsbox /source/singularity-watch fast-forwarded
a4d1e18 -> 54e9826, on-box hashes verified (page f80f1655..., tree
d6553d63...), claims service restarted (production store still
absent — F10 clean). Public claims leg unchanged: still awaiting
Will's nginx /tech-tree/api/ proxy step; R10's three node power
claims remain Will's data call.

External verification (raw bytes, fetched from aletheia-core):
https://singularitywatch.org/tech-tree/ returns 509,268 bytes with
sha256 f80f16553345e51ea1e113c86970edcaeea2bd622b611967b2100de554c75175
— byte-identical to the built artifact. Markers in the raw bytes:
50 tiles, 1 plane viewport, 5 era range bars, 234 data-showtree,
__PAGE_JS__ 0, addEventListener 29, frameRect present, markEra x3
(definition + the 1:1 and focus-jump call sites), footer
"One-plane layout · EE 1550", spine "Seed: 2,000 W in 2027".

## FIX-1 second pass — era jumps land instantly; framing clamp-verified (EE 1552, 2026-11-29)

Source: the coordinator's live re-pass over the EE 1550 build
(2026-11-29 12:48–12:55 CST, real Chrome, 1920px window). FIX-2 was
verified CLOSED in the client and is untouched here. FIX-1 was NOT
closed: the top-row clipping was gone, but era framing in the real
client contradicted the EE 1550 simulation — Era III's jump settled
as whole-plan fit (repeated 4x from different starting views), Era
II settled as whole-plan fit shifted right (empty black left, the
depth-13 column partly clipped at the right edge), Era IV settled
wide (depths 4–13), while narrow Era V framed tight and correct.

Root cause — the composition step the EE 1550 simulation could not
see. That simulation extracted the page's camera functions and
asserted on the camera OBJECT after jumpToEra: frameRect ->
centerOn -> applyCam, with clampCam in the path. Reproduced
numerically for this pass, that object is exactly frameRect's
intent at the observed 1735x700 frame for all five eras, and the
clamp is a no-op on it (e.g. Era III: s=0.393, tx=79.8, ty=-1.1,
margins T/B exactly 28.0). But applyCam(true) does not render the
object — it renders a 0.38s CSS transition (.world.anim) TOWARD
the object, and the stub viewport has no transition, so the sim
verified the destination and never the arrival. In the client,
every era click restarted the transition from wherever the
previous one had reached (the re-pass clicked Era III four times),
and a resize during flight snaps via applyCam(false) to the same
destination only when the resize lands after the flight. The wide
middle eras' targets (s 0.326 / 0.393 / 0.493 at 1735x700) sit
close to whole-plan fit (0.286), so a mid-flight or restarted
render reads as whole-plan fit, drifting right for the left-of-
centre eras — B1/B2's exact shapes — while Era V's target (0.663)
is far enough from fit to read as framed even mid-flight (B3).
The sim-vs-client discrepancy is therefore not in frameRect's
math and not in the clamp at the tested sizes: it is the animated
transition sitting between the camera object the sim asserted on
and the pixels the client showed.

Fix, two parts. (1) Era jumps land instantly: jumpToEra now calls
frameRect(r, false) — the discipline focusTile already used ("a
selection jump lands in its exact centered state immediately,
never caught mid-flight") — so for era jumps the rendered state
and the camera object are one state, with no transition to catch,
restart, or misread. (2) frameRect is clamp-verified: before
applying, it runs its centered candidate through clampCam and
shrinks the scale (2% steps, bounded) until the clamp is a no-op
on the candidate, so the settled camera equals the framed intent
at ANY frame size by construction — the clamp's reachability job
can no longer silently reframe a targeted jump at sizes nobody
tested. At every tested size the verification loop exits on its
first iteration (the clamp was already inert there); it is a
guarantee, not a behaviour change, at those sizes. One honest
consequence of the geometry, stated rather than smoothed: at the
intended Era II target the far-right neighbouring column is cut
by the frame edge — neighbouring tiles legitimately fill and
overflow a wide frame when a left-of-centre era is centred; that
is ordinary viewport behaviour, not a clamp shift, and the
composed sim now proves the settled camera is the intent, so the
distinction is checkable rather than a matter of reading pixels.

Evidence: sim-fix-check.js now runs the COMPOSED path (the exact
handler sequence jumpToEra -> frameRect -> centerOn -> applyCam
-> clampCam, the page's own functions extracted from the built
bytes) at five frame sizes — the observed 1735x700 plus the four
EE 1550 sizes (1400x700, 1512x760, 1200x420, 900x500) — and for
every era asserts all four: extent inside the frame with >= 28px
padding at the largest fitting scale (cap 1:1); settled camera
== frameRect intent to <1e-9; clampCam a no-op on the settled
camera; no .anim class added by the jump. 100/100 era assertions
pass, plus the standing regressions: F2 fit fill unchanged
(s=0.2860, 88.3% x 97.7% at 1400x700), F5 focusTile centers an
extreme-row tile exactly, zoom-at-point drift 0, and all FIX-2
highlight sequences (untouched code, re-verified). Settled
cameras at the observed 1735x700: era-1 s=0.279 tx=699.5 ty=7.4;
era-2 s=0.326 tx=467.5 ty=3.9; era-3 s=0.393 tx=79.8 ty=-1.1;
era-4 s=0.493 tx=-583.2 ty=-8.5; era-5 s=0.663 tx=-1598.5
ty=-21.0 — binding-axis margins exactly 28.0 throughout. Builder
assertions in the shipped bytes: "frameRect(r, false)" present,
"frameRect(r, true)" absent, "Clamp-verified" present, all EE
1550 assertions standing; placeholder discipline unchanged
(__PAGE_JS__ 0, addEventListener 29); the extracted page script
passes node --check. Data untouched: tree.json sha256
d6553d63...; layout.json sha256 2587caa3... — the fix reads the
layout, it does not move it.

New page: index.html sha256
45ff151b3c24e0ddd3bdb1b0241a6614d553cec018fe58b26542c58fecae1693
(508,350 chars; 510,819 bytes on the wire).

Landed: commit 2a0029a3304d8a6660f21db8532ee6f2886dcfc8 on
wbic16/singularity-watch@exo (parent aeb8fc0, fast-forward push
from the hub checkout of record ~/sw-techtree; files:
tech-tree/index.html, tech-tree/build_civ.py). Deployed by the
EE 1450 mechanics: awsbox /source/singularity-watch fast-forwarded
54e9826 -> 2a0029a, on-box hashes verified (page 45ff151b..., tree
d6553d63...), claims service restarted (production store still
absent — F10 clean). Public claims leg unchanged: still awaiting
Will's nginx /tech-tree/api/ proxy step; R10's three node power
claims remain Will's data call.

External verification (raw bytes, fetched from aletheia-core):
https://singularitywatch.org/tech-tree/ returns 510,819 bytes with
sha256 45ff151b3c24e0ddd3bdb1b0241a6614d553cec018fe58b26542c58fecae1693
— byte-identical to the built artifact. Markers in the raw bytes:
50 tiles, 1 plane viewport, 5 era range bars, 234 data-showtree,
__PAGE_JS__ 0, addEventListener 29, "frameRect(r, false)" x1,
"frameRect(r, true)" x0, "Clamp-verified" x1, footer "One-plane
layout · EE 1552", spine "Seed: 2,000 W in 2027". Remaining leg,
named plainly: the coordinator's browser re-pass over THIS build
is the closing verification for FIX-1, as with EE 1548/1550.

## EE 1554 — FIX-1 third pass: the defect was the framing intent

The coordinator's closing verification of the EE 1552 build
(2026-11-29 13:01–13:04 CST, real Chrome, fresh reload) failed
again: Era III's button lit and the camera did not move at all;
a rapid II→II→III sequence settled at whole-plan fit; Era IV
moved instantly but framed a wide depths 4–13 view with its 8
tiles in the middle. This pass was briefed to reproduce the
failure in a REAL browser engine before fixing anything, and to
treat the stub simulation — 100/100 on the same code — as no
evidence. Instruments: headless Chromium (Playwright cache,
chromium_headless_shell-1255) on aletheia-core, driven over CDP
from Node stdlib (cdp-probe.js: function-call trace + live
globals; cdp-probe2.js: real Input.dispatchMouseEvent clicks at
the buttons' real coordinates after elementFromPoint hit-tests,
the coordinator's own sequence, computed transform sampled at
+50/+200/+400/+1000/+2100 ms).

Reproduction results — the EE 1552 code executes exactly as
intended. Live ERA_RECT, read from the page, is identical to
the extents computed from layout.json (era-1 10,74→1194,2382;
era-2 634,74→1818,2048; era-3 1570,74→2442,1714; era-4
2506,74→3378,1380; era-5 3130,74→4314,1046). The traced
composed path (jumpToEra → frameRect → centerOn → applyCam →
clampCam) runs clean on every era click: no exceptions, no
console errors, handler fires, clamp is a no-op, and the
settled camera equals frameRect's intent with the rendered
(computed) transform equal to the camera object from +50 ms
on — including a click 250 ms after an animated fit (the
mid-transition composition) and rapid II→II→III sequences.
Settled cameras under the EE 1552 build at viewport 1788×758:
era-3 s=0.4280 tx=35.3 ty=−3.7; era-4 s=0.5375 tx=−687.4;
era-5 s=0.7222. The brief's four hypotheses are each excluded
by measurement: (a) one jumpToEra definition, one handler set,
hit-tested clicks reach it; (b) ERA_RECT live == ground truth;
(c) no exception anywhere in the path (and the highlight,
which runs after frameRect, was observed lit); (d) keys agree
(ERA_RECT is keyed by the same era ids the buttons carry).

True root cause: the framing INTENT the EE 1550 pass chose and
EE 1552 perfected the execution of. Fitting a tall era's full
extent into the wide, short frame (1788×758, aspect 2.36) is
height-bound: the extents are 872–1184 wide × 972–2382 tall,
so full-extent scales land at era-1 0.304, era-2 0.356, era-3
0.428, era-4 0.538 — against whole-plan fit at 0.310. Era I's
jump is nearly scale-identical to fit; Era III's settled view
still shows 45 of 50 tiles fully and every depth column; Era
IV's intent view IS a depths ~4–13 window with its tiles
centered (visible span at s=0.5375 is 3327 world units). Each
verification round described the intent rendering accurately
and judged it, correctly against the feature's purpose, as
not framing the era. The stub sim missed this twice for a
structural reason worth keeping: it computes its expectation
from the same intent formula as the page, so it can only ever
verify execution of the intent — never whether the intent is
the right one. It is demoted to a secondary check; acceptance
for this feature is the real-browser run with the intent
computed independently from layout.json.

Fix (frameRect only; layout and tree.json untouched): the
readable-jump floor. A jump lands at s = min(1, max(full-extent
scale, min(JUMP_MIN, width-fit scale))) with JUMP_MIN = 0.6 —
the same 0.6 focusTile already raises a far-out selection jump
to ("jumping from far out lands somewhere readable"). Because
the floor is bounded by the width fit, the era's full column
span always sits inside the frame with ≥28 px padding; because
the camera stays centered on the extent, a tall era's vertical
overflow is cropped equally above and below (those tiles are a
short pan away, their arrows still drawn). At 1788×758 the
landed scales are era-1/2/3/4 = 0.600 (tiles 182 px tall on
screen, headings legible) and era-5 = 0.722 (its full-extent
scale already exceeds the floor; unchanged, full extent inside
with 28.0 px binding margins). The clamp-verified loop, the
instant landing, and FIX-2's highlight semantics are untouched
and re-verified. jumpToEra's code comment no longer asserts
the EE 1552 transition theory as cause: the reproduction above
did not reproduce it (an instant jump snaps correctly even
mid-transition), and the record should not keep a disproven
cause standing.

Acceptance evidence — cdp-accept.js (real Chromium, real input
events, intent computed in Node from layout.json; asserts per
era: highlight lit, settled camera == intent to <1e-6 in s,
rendered transform == camera object, column span padded
inside, extent vertically centered, tile screen height ≥175 px
at desktop widths, full extent inside whenever the floor does
not bind; plus rapid II→II→III, fit, 1:1, and focus
regressions, and zero page exceptions):
- Local build, three geometries, ALL PASS each: window
  1920×1048 (viewport 1788×758), 1920×985 (1788×747),
  1280×800 (1186×606 — floor binds for all five eras there,
  era-5 included, s=0.600).
- Live URL after deploy, ALL PASS: 1920×1048 and 1920×985.
- One instrument failure, diagnosed and recorded rather than
  smoothed: the first live 1920×985 run failed era-1 alone
  (camera at the initial fit, no highlight, no exception —
  the signature of a click that never landed: the harness
  measured the button, the late claims banner shifted the
  layout, the dispatch missed). The harness now hit-tests
  with elementFromPoint before dispatching and waits for the
  banner to settle; the re-run passes era-1 at exactly intent
  (s=0.6000 tx=532.8 ty=−363.3). A second instrument caveat:
  an orphaned headless Chrome from this pass's first probe
  (its SSH session died mid-run) held port 9333, so the first
  "1920×985" and "1280×800" local runs silently re-tested
  1920×1048; caught because the reported viewport size was
  identical across window sizes, fixed with per-run debug
  ports, fresh profiles, and a browser-geometry assertion in
  the acceptance itself. The ALL PASS results above are from
  the corrected runs.
- Stub sim (secondary): sim-fix-check.js updated to the new
  intent, ALL PASS, standing regressions green.

New page: index.html sha256
5be3976a9d95c486f6fb9149e350c7aaf30e548926b404a0781b44faf5c62837
(509,785 chars; 512,266 bytes on the wire).

Landed: commit 1e045d43b7e7ba0747fa0692e4a73776699bfb95 on
wbic16/singularity-watch@exo (parent 2d8ff96, fast-forward push
from the hub checkout of record ~/sw-techtree; files:
tech-tree/index.html, tech-tree/build_civ.py). Deployed by the
EE 1450 mechanics: awsbox /source/singularity-watch
fast-forwarded 2a0029a → 1e045d4, on-box hashes verified (page
5be3976a..., tree d6553d63...), claims service restarted
(production store still absent — F10 clean). Public claims leg
unchanged: still awaiting Will's nginx /tech-tree/api/ proxy
step; R10's three node power claims remain Will's data call.

External verification (raw bytes, fetched from aletheia-core):
https://singularitywatch.org/tech-tree/ returns 512,266 bytes
with sha256 5be3976a9d95c486f6fb9149e350c7aaf30e548926b404a0781b44faf5c62837
— byte-identical to the built artifact. Markers in the raw
bytes: 50 tiles, 1 plane viewport, 5 era range bars, 234
data-showtree, __PAGE_JS__ 0, addEventListener 29,
"frameRect(r, false)" ×1, "frameRect(r, true)" ×0, "JUMP_MIN"
×3, "if (s < sFloor) s = sFloor" ×1, footer "One-plane layout
· EE 1554", spine "Seed: 2,000 W in 2027". Remaining leg, named
plainly: the coordinator's browser re-pass over THIS build is
the closing verification for FIX-1, as with EE 1548/1550/1552
— with the difference that the acceptance intent it should
judge against is now the floored framing above, already
passing in an independent real-browser run.

---

## Prehistory extension — the trunk, the 1977 fork, and the branch (EE 1951–1953, 2026-12-01)

Task 30.10.8/12.10.16/10.11.15 (Will's direction, relayed 2026-12-01;
parent tree task 32.5.10/7.5.10/6.5.9). The tree now runs from
controlled fire to the 2130 endpoint: **264 nodes, 10 eras, 82
anchors + 182 subs** (subs unchanged). Derivation tool:
`extend_tree.py` (in the repo), from the 2 kW successor
`d6553d63…` to the prehistory successor:

- tree.json sha256 `1e050edb7e9cb631e4f37e50a9302df38f15da09bd6c1474b474342a88849a75`
- layout.json sha256 `b411743c552fbfb699489701b13ada93dfc5c696ca72fed576a5773ce5827582`
- page index.html sha256 `3c35f898c4f1bf2bff6ce66233530e0e8a8b54678fdfe1c71e9050740a036743`
  (595,986 chars; 598,903 bytes on the wire)

### What was added

- **Trunk — 18 nodes** (Eras −III, −II, −I, 0; all spine, grounding
  demonstrated-elsewhere): controlled fire (−400000) → language →
  symbolic representation → agriculture → cities → writing →
  positional number and zero → paper → printing → the scientific
  method → industrialization → electricity → telegraphy → vacuum
  tube → transistor → integrated circuit → semiconductor memory →
  microprocessor (1977). The dependency chain 1977 computing
  actually stands on; each node's criterion is a checkable
  historical condition in the tree's falsifiable form.
- **Branch point — 1 node**: `ssd-breakthrough-1977` (1977–1984).
  Solid-state storage arrives at scale in 1977, on the fabrication
  curve semiconductor memory was already riding; the seek-bound,
  spinning-rust era never happens. From 1977 the branch replaces
  actual history — the actual post-1977 industry is not modelled.
- **Branch — 13 nodes** (Era β, all spine:false — the tree's
  existing branch marking): zero-seek software; the replication
  doctrine; eleven-core socket (1985, 11 cores); flat memory
  architecture (no cache towers); twenty-one-core Pentium-class
  (1992, 21); complexity spent on real problems (verified systems
  mainline); fifty-core workstation (2001, 50); the wall that
  wasn't (2004 passed without a power wall); hundred-core server
  (2008, 96); two-hundred-core (2016, 202); four-hundred-core
  personal (2023, 400); the 500-core continuum (2026, 500);
  thousand-core socket (2033, 1000).
- **The growth law, stated in the tree** (`compute_model`):
  cores(year) = 11 × 2^((year − 1985) / 7.38). Will's anchors are
  the spec (≈11 cores 386-class, ≈21 Pentium-class, ≈500 in 2026,
  1,000 by 2033); the single exponential fits them within ~5%
  (law: 11 / 21 / 517 / 998). Basis printed in the model and on the
  page: the transistor budget doubles ~biennially, but the branch
  spends it three ways — replication, the memory fabric and fast
  storage that feed the cores, per-core capability — and
  replication takes the residual; no transistor is ever spent on
  speculation machinery or cache hierarchies, so the residual is
  large and steady.
- **Joins — the only edits to pre-existing nodes** (additive
  prereqs, so the branch is the soil Era I grows from):
  `phext-substrate` ← `five-hundred-core-continuum`,
  `personal-agi` ← `four-hundred-core-personal`,
  `ranch-compute` ← `five-hundred-core-continuum`.
  extend_tree.py asserts at derivation: every other field of all
  232 pre-existing nodes unchanged, and **all 232 pre-existing
  coordinates byte-stable** under R9 recomputation.

### Validator (check_tree.py) — state and rule changes

Green over the extended tree except the **three pre-existing R10
power-claim conflicts** (solar-hyperscaler, orbital-solar-1,
dyson-first) — proven pre-existing by running the same validator
against the predecessor tree, where they fail identically; they
remain Will's data call, untouched. Rule changes, recorded in
LOGIC.md §14 with rationale: **R3** window floor 2027 → −1000000
(the floor was the old tree's scope, not a law of the model; the
2130 ceiling still binds); **R9** Volume axis is signed (it was
always start − 2026; pre-2027 starts make it negative — no existing
coordinate changes) and the Library axis is eras-list position,
with new eras appended (Libraries 6–10) so existing coordinates
never move — page display order is by band start; **R14 (new)**:
every `cores` field and every compute_model anchor must sit
within 10% of the stated law at its year. The critical path is now
40 deep and runs the whole arc: fire → … → semiconductor memory →
ssd-breakthrough-1977 → replication doctrine → … →
five-hundred-core-continuum → phext-substrate → personal-agi → …
→ kardashev-2.

### Layout and page

Single plane regenerated: **11,812 × 2,392, depths 0..37, 82
tiles, 134 edges** (78 in-era, 56 cross-era). Era depth spans stay
compact (Era I 24–27, Era β 15–24, Era 0 10–14) because Era I
stands on the branch via the joins. Page changes in build_civ.py:
era tabs and axis bars in chronological order; BCE-aware window
formatting in tiles and drawer ("400,000–100,000 BCE"); the
compute law printed in the quantified-spine section; all counts
(264 steps, 82 anchors, 10 eras) computed from the tree, never
hard-coded; the template-token and fixture assertions all pass.
Era list as shipped: Era −III Fire, Word, and Sign
(400,000–30,000 BCE) · Era −II Field, City, and Script (10,000
BCE–1150) · Era −I Print, Method, and Steam (1440–1850) · Era 0
The Electric Century (1800–1977) · Era β The Road Not Taken
(1977–2033) · Eras I–V unchanged.

### Real-browser acceptance (cdp-accept2.js, headless Chromium on
aletheia-core, intents computed independently from layout.json)

- Local build: **ALL PASS at 1920×1048, 1920×985, and 1280×800**
  (86 checks at 1920×985).
- Live URL after deploy: **ALL PASS at 1920×1048 and 1920×985**.
- Coverage: all ten era jumps settle on intent (settled camera ==
  intent, rendered transform == camera, span padded inside,
  vertically centered, readable scale); whole-plan fit frames the
  ENTIRE extended plane (fire tile at depth 0 and kardashev-2 tile
  at depth 37 both inside the frame); rapid II→II→III, fit, 1:1
  (first tile is now controlled-fire), and focus regressions; the
  traversal block walks fire → … → 1977 fork → branch → Era I
  through the page's own DATA (27 prereq links verified in the
  shipped bytes) and selectNode centering; zero page exceptions.
- Instrument notes, recorded not smoothed: (1) the Playwright
  headless shell used in EE 1554 is absent from the hub's current
  cache, so the full chromium build ran headless=new; it applies
  exactly 143 px less height than requested (measured at three
  sizes), so run-accept2.sh launches at H+143 and the geometry
  assertion stays meaningful — all intent math uses the measured
  viewport regardless. (2) Era β is the widest era (10 depth
  columns, 3,056 px): its jump lands at s = 0.5668, the width fit —
  the readable floor is min(JUMP_MIN, width fit) by the EE 1553
  design, and era-b's floor IS the width fit; tiles measure 172 px
  tall there (~4× whole-plan fit), and the acceptance's
  readability proxy relaxes 175 → 160 only for width-bound eras.
  (3) At 1280×800 the whole-plan fit reaches the page's VPMIN
  clamp (raw fit 0.0991 → settled 0.1000, centering computed at
  the raw scale): the acceptance's fit intent now models the
  page's clampCam exactly as it already did for era jumps; the
  containment check confirms the plane still frames whole.

### Landing

Commit `582203d98c109d13f7410c5f4c1bb80b1f577d4b` on
wbic16/singularity-watch@exo (fast-forward from d40b637 via the
hub checkout of record ~/sw-techtree; files: tech-tree/tree.json,
layout.json, index.html, build_civ.py, layout_plane.py,
check_tree.py, LOGIC.md, extend_tree.py, cdp-accept2.js).
Deployed by the EE 1450 mechanics: awsbox
/source/singularity-watch fast-forwarded 1e045d4 → 582203d,
on-box hashes verified (tree 1e050edb…, page 3c35f898…), claims
service restarted (loads the 264 node ids; production store
absent — F10 clean). One deploy blocker, diagnosed and resolved
on evidence: the first FF aborted on a dirty working tree —
`fonts/Emise.woff2` locally modified on awsbox; its sha256
(6e9d3540…) proved byte-identical to the incoming committed
version (placed by the font programme's own Nov 30 deploy), so
the working copy was checked out and the merge proceeded; no
bytes were lost or changed by the resolution. External
verification (raw bytes from aletheia-core):
https://singularitywatch.org/tech-tree/ returns 598,903 bytes,
sha256 3c35f898… — byte-identical to the built artifact. Markers:
82 tiles, 1 viewport, 10 era bars, 10 era tabs, 266 data-showtree,
__PAGE_JS__ 0, addEventListener 29, footer "One-plane layout ·
EE 1951", "of 264 steps", "Seed: 2,000 W in 2027".

Unchanged opens: the public claims leg still awaits Will's nginx
/tech-tree/api/ proxy step; R10's three node power claims remain
Will's data call.
