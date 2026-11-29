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
