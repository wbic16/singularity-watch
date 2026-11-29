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
