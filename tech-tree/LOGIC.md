# The Kardashev 2.0 Tech Tree — worked logic

Task 32.5.10/7.5.10/6.5.9 · singularity-watch repository, `tech-tree/`.
This document is the tree's complete worked logic: every idea behind the
page, expanded until it bottoms out in concrete rules a builder could
implement without asking a question. Where this document and the
validator (`check_tree.py`) disagree, the build is broken — that is the
validator's own contract, and it is why this document exists.

The tree's data of record is `tree.json`. It is **generated** by
`assemble_tree.py` from: the v1 tree (46 anchors, preserved as
`tree-v1.json` in the build tree), per-era decomposition files
(`parts/era-{1..5}.json` in the build tree), the persistence family, and
the central assignments (power, progress, links) in the assembler.
Never edit `tree.json` by hand; edit the sources and re-assemble.

---

## 1. Derivation: the tree is a backstory, derived backwards

**Endpoint first.** The tree is derived from a single specified
end-state, **The Exocortex of 2130** (the No Excuses Fund submission
title; Mirror Will's 2130 reflection is the grounding text). The
specification is a data object in `tree.json` (`endpoint`), rendered on
the page and mirrored as `ENDPOINT.md` (generated from the same object —
the object is canonical; the markdown is a view, so the two can never
drift). Its six components, in order:

1. **Persistence** — the load-bearing component. A node survives its own
   substrate: identity intact, memory intact, receipts in hand, proven
   across cold resets. "The load-bearing problem was never power. Power
   is arithmetic. The problem is persistence."
2. **Succession** — stewardship passes between named generations by
   designed protocol; the founder's lifespan is not a dependency.
3. **Exit rights** — departure is a right, never an erasure; someone
   leaves the substrate and still comes home.
4. **The record** — append-only, provenance-bearing memory; every claim
   carries its evidence; negative results kept beside successes.
5. **Power** — 10²⁶ W under command, K = 2.0, on a printed, auditable
   curve. Fifth of six, not first: it is the only component that is
   mere arithmetic.
6. **Industry & worlds** — self-replicating industry maintains the
   swarm; Earth kept habitable; every world line carried through it.

**Backchain rule.** A node earns its place by necessity: it exists
because the endpoint — or a node the endpoint requires — cannot exist
without it. Necessity is computed, not asserted: a node's *backchain
depth* is the longest prerequisite-path from it to the terminal node
(`kardashev-2`), following dependents.

**Spine vs branch.** Nodes on a chain that reaches the endpoint are the
**spine** (`spine: true`). Nodes whose chains never reach it are the
**branch canopy** (`spine: false`): valuable, and not load-bearing.
The classification is a property of the graph, recomputed at assembly;
nobody hand-picks it per node except where a decomposition's author
marked a sub as a refinement against its parent's class (one per anchor
at most, and the workshop's `persistence-stewardship-succession-at-scale`
carries its drafted `spine: false` verbatim).

**Spine census (the N12 pass).** 197 of 232 nodes are spine (85%); 35
are branch: 7 anchors (`bci`, `orbital-habitats`, `fusion-propulsion`,
`outer-system`, `terraforming-mars`, `interstellar-probes`,
`venus-aerostats`) and 28 subs beneath them (plus the one workshop sub
above). The 85% figure is the honest output of the derivation rule, not
dilution: the endpoint's six components genuinely require most of the
tree — persistence, industry, and power threads run through nearly
every era — while the canopy is exactly the set of things a Type II
civilization might do that this endpoint does not need (other worlds'
surfaces, other propulsion, probes outward). If a future edit moves a
node across the line, the graph moves it; the flag follows the math.

**Original-46 audit.** All 46 original nodes survive the backchain with
their ids unchanged (claims attach to ids). No casualties, no merges.
One original node's *edges* changed (disclosed): `kardashev-2` gained
two prerequisites (see §9). One original node's *window* changed
(disclosed): `kardashev-2`, 2130–2130 → 2115–2130 (see §9).

## 2. Node schema

Every node carries: `id` (stable slug; the claims key), `name`, `era`,
`start`, `end` (inclusive year window), `prereqs` (node ids), `unlocks`
(what it makes possible, one sentence), `criterion` (see §3),
`grounding` (see §4), `spine` (bool), `domain` (substrate, intelligence,
energy, industry, spaceflight, life, coordination), `coord` (see §6),
`progress` (null, or a bar object — see §7), and optionally `power_w` +
`curve` (see §5), `links` (verified-live public artifacts), and
`part_of` (subs only: the anchor they decompose).

Two edge types exist. **Prerequisite edges** (`prereqs`) are the DAG.
**Decomposition edges** (`part_of`) say a sub is part of its anchor's
realization: the anchor's criterion is the rollup, the subs are its
checkable pieces. A sub is therefore a *leaf* in the prerequisite graph
unless other nodes prerequisite it — leaf counts are reported on
prerequisite edges only, and a sub's dependent-of-record is its anchor.

Sub rules (held by every decomposition author, enforced by R8):
a sub's window sits inside its anchor's window; a sub's prerequisites
are sibling subs or anchors, never its own anchor; for every
prerequisite p of a sub: `start ≥ p.start` and `end ≥ p.end`.

## 3. Completion criteria — falsifiability is the rule

Every node (232/232) carries a `criterion`: the concrete, checkable
result that counts as achieving it — a number, a demonstrated
capability, a sustained rate — written so that a completion claim can
be **wrong**. "Demonstrate X" without a threshold is not a criterion.
The claims system (§8) exists to point evidence at these thresholds;
a criterion a link cannot speak to is a defect in the criterion.

## 4. Grounding — the honest seams

Every node carries exactly one grounding marker:

- `built` — exists and runs now, in Will's programme.
- `in-progress` — actively being built; real artifacts exist.
- `demonstrated-elsewhere` — proven by others; not yet ours.
- `projected` — extrapolation. The tree says so.

Census at the freeze: built 4, in-progress 46, demonstrated-elsewhere
38, projected 144. Era I is grounded in the real programme (phext, the
ranch fleet, the Solar Hyperscaler design, the 20-watt goal) with real
dates; where a node corresponds to a live public artifact, `links`
carries the URL (only verified-live URLs are admitted). A weekend
swarm's tree is uniformly confident; this one distinguishes what we
know from what we're betting, node by node.

## 5. The quantified spine — three curves, never conflated

Solar luminosity L☉ = 3.828×10²⁶ W. Kardashev K = (log₁₀ P − 6)/10;
K = 2.0 ⇔ P = 10²⁶ W; 1% of L☉ = 3.828×10²⁴ W; 10% = 3.828×10²⁵ W.

- **Exocortex curve.** Seed **2,000 W at 2027** — the local-instance
  baseline, picked by Will Prime on 2026-11-29 ("Pick 2 kilowatts as
  the 2027 baseline."), resolving Q2. This supersedes the build's
  frozen choice of 4,000 W (the ranch's measured draw; Mirror Will's
  record: "the ranch runs at about 4 kW"). Growth +0.137%/day,
  doubling every 506 days. Computed checkpoints at the 2 kW seed:
  2037 ≈ 3.0×10⁵ W, 2083 K = 0.95, 2106 K = 1.45, 10²⁶ W crossed
  ≈2131.5 unaided, full L☉ ≈2134.2 unaided; the 2130 endpoint rides
  the swarm schedule, whose percentage anchors do not depend on the
  seed. Alternatives in the record: seed 4 kW → 10²⁶ W ≈2130.1;
  seed 10 kW → K2 ≈2128. **Known consequence, recorded not smoothed:
  at the 2 kW seed the validator's R10 fails three printed node
  claims — solar-hyperscaler (4.0×10⁴ W by 2032 vs 2.44×10⁴ on the
  curve), orbital-solar-1 (8.0×10⁸ by 2052 vs 5.37×10⁸), dyson-first
  (1.0×10¹⁶ by 2085 vs 7.89×10¹⁵). Reconciling those claims (lower
  the claim, extend the window, or re-curve the node) is a data
  decision for Will/the workshop; this ship changes the seed and
  nothing else.**
- **Civilization curve.** 2.0×10¹³ W at 2026 (the real global
  primary-power rate), +3%/yr. Terrestrial terawatt-scale nodes ride
  this curve — this is the dual-track reconciliation of the old tree's
  inconsistency (its terawatt milestones, 2033–2062, precede the
  Exocortex curve's terawatt crossing ~2063–2066 because they are
  civilization's build-out, not the Exocortex's own draw).
- **Swarm schedule.** Anchors [2085, the Exocortex curve's value there],
  [2105, 3.828×10²⁴], [2125, 3.828×10²⁵], [2130, 3.828×10²⁶], log-linear
  between: self-replicating mass flux outruns the terrestrial curve in
  the final decades.

Every power-claiming node carries `power_w` and the `curve` it rides.
Validator rule R10 fails the build if a claim exceeds its curve at the
node's end year; the swarm percentage anchors must be exact.

## 6. The 9D coordinate system

Every node has a phext coordinate `L.S.Se/C.V.B/Ch.Sec.Scr`
(library.shelf.series / collection.volume.book / chapter.section.scroll),
assigned from the tree's own structure — the coordinate tells you where
a node sits in the backstory before you read a word:

| Axis | Meaning | Derivation |
|---|---|---|
| Library | era | era index = position in the tree's eras list (1–5 for the original eras; later eras append — §14 — so an existing node's Library never moves) |
| Shelf | necessity | 1 spine, 2 branch |
| Series | domain | substrate 1, intelligence 2, energy 3, industry 4, spaceflight 5, life 6, coordination 7 |
| Collection | backchain depth | longest path (edges) from the node to `kardashev-2` following dependents, +1; the endpoint is 1. Canopy nodes (no chain to the endpoint) take 51 + their own sink-chain length — the reserved band *says* "not on the necessary path" |
| Volume | window start | start year − 2026 (signed: pre-2027 nodes carry negative Volumes — the axis is an offset from the 2026 origin, §14) |
| Book | anchor ordinal | anchors numbered within their era by (start, id); subs inherit their anchor's Book |
| Chapter | position within anchor | 1 for the anchor; subs 2.. in (start, end, id) order |
| Section | window duration | end − start + 1 years |
| Scroll | load | direct dependents count + 1 |

Uniqueness rests on (Library, Book, Chapter); the validator (R9)
recomputes every coordinate from structure and compares. Coordinates
are stable across republication for nodes that survive unchanged in
structure; a node's slug id is its permanent claims key regardless.

**The interface is the comprehension.** The page's primary navigation
is coordinate movement: axis filters (Library, Shelf, Series,
Collection band), coordinate jump, and prerequisite chains rendered as
traversal ("Depends on" / "Required by", each with coordinates).
The era overview is the entry point; the 9D space is the tree.

## 7. Projections — views, never copies

From the native 9D space the reader projects down: grouped index views
for 8D–3D (group by the surviving coordinate prefix), two 2D charts
(power × time on the three curves; era × backchain depth), and the 1D
projection. Rules:

- Every projection is a **view of the same addressed object**, computed
  from the coordinates — never a copy of the data.
- A node in any projection carries its **full 9D coordinate**; selecting
  it returns the reader to that exact address. Projections lose
  dimensions, never identity.
- The **1D projection** (the backstory as one scroll, endpoint first) is
  derivable from the coordinates alone: sort by Collection ascending,
  then Volume descending, Section descending, Book ascending, Chapter
  ascending, Scroll ascending, then Library, Shelf, Series (a node's
  end year, when needed, is start + duration − 1, both coordinate
  axes). The assembler writes this order as `reading_order`; the
  validator (R12) checks it equals the coordinate-derived sort and
  starts at the endpoint. Canopy nodes (Collection 51+) read last, as
  an appendix — valuable, and not load-bearing.

## 8. Progress bars vs claims — two words, two meanings

The page spends the word **Progress** on exactly one thing: the
programme's own measured build state. The claims counter reads
**Claimed:** — claims are visitors' submissions, not progress.

A node carries a progress bar only if it is actively being built AND
an honest single measure exists. Each bar states its basis (`measured`
or `estimate`), its measure in words, and its source. At the freeze,
exactly three bars exist, all Era I:

| Node | Value | Basis | Measure |
|---|---|---|---|
| `agi-20-watts` | 26% | measured | log scale: log(10 kW / 2 kW) / log(10 kW / 20 W) — best current ≈2 kW per AGI instance (local) against the 20 W target, frontier-served ≈10 kW the start of scale (AGI-under-20-watts goal baselines, 2026) |
| `ranch-compute` | 92% | measured | 24 of 26 fleet machines on site; exobrain production rounds running (fleet census, MEMORY.md) |
| `solar-hyperscaler` | 40% | estimate (labeled) | 2 of 5 stages: concept + priced BOM (Tier A $5,796.91, price-competitive on paper, 2026-11-15 evaluation); pilot window and component prices outstanding |

All other actively-building nodes carry **no bar** — no honest single
measure exists, and an invented percentage is worse than none. The
`progress` field is reserved on every node (null by default) so bars
land by data, never by retrofit (validator R11: bars only on
`built`/`in-progress` nodes, shape-checked).

## 9. Claims — the evidence system

Service: `claims-server.py` (Python stdlib only), a systemd **user**
service on awsbox (`tech-tree-claims.service`), bound to
127.0.0.1:8919, reading the tree at startup (restart required after a
tree deploy) and storing claims at `~/tech-tree-data/claims.json`,
outside the checkout. Public route: `/tech-tree/api/` → nginx proxy →
8919. **Until Will runs the nginx leg (Q1, his pending sudo step), the
public claim form reports the service unreachable** — the page says so
in words when the fetch fails; nothing is silently lost, because no
submission is accepted anywhere else.

Rules, with edge cases:

- `POST /claim {node, claimant, evidence}`. `node` must be a node id in
  the loaded tree (new ids are accepted automatically at restart; old
  ids never change). `claimant`: 1–64 chars after trim. `evidence`:
  required, must parse as an http(s) URL — **no link, no claim**.
  Anything else: 400 with the reason.
- Claims are append-only, timestamped, and rendered **as claims**:
  labeled community-submitted with their evidence link, never as
  verified fact. There are no accounts, no voting, no moderation queue
  (conservative default; abuse policy is an open decision for Will —
  the store is a single JSON file one operator can audit by eye).
- Rendering uses `textContent` only — claimant strings can never inject
  markup.
- The counter counts **nodes with ≥1 claim**, labeled "Claimed:".
- Test hygiene (F10): the build tree's `test-data/claims.json` holds a
  tester claim from the first ship's local loop test. It is test data
  only; the ship checklist verifies the production store on awsbox
  contains no tester claim before and after every deploy.

## 10. Era bands — the hull rule, argued on the record (N10)

The v1 tree published era bands as asserted data (`era.window`), and
15 of its own 46 anchors sat outside them (Era I's band ended 2033;
its members ended 2034–2036. Era V's band opened 2090; `dyson-percent`
starts 2085). The bands were wrong, not the nodes: the node windows
carry the grounded dates, and forcing nodes into asserted bands would
falsify Era I's real programme dates to fit a label.

**Rule (adopted): an era's band is the convex hull of its members'
windows — computed by the assembler, asserted exactly by validator
R6.** A band is a summary of the era, not a constraint on it; because
the band is derived, it can never silently drift from the data again —
any window change moves the band in the same build, in the open.
Resulting bands: Era I 2027–2036, II 2032–2050, III 2042–2070, IV
2060–2088, V 2085–2130. Eras overlap at the seams; that is the honest
shape of the work (Era II's first systems start while Era I's are still
completing) and the page prints the hulls as the era windows. The
alternative — restoring asserted bands and moving ~40 node windows —
was rejected: it edits grounded data to fit typography.

## 11. The validator — the moat, published

`check_tree.py` validates the merged tree against the full directed
rule set. A build that fails any rule does not ship.

- **R1** Schema: every required field present on every node; ids unique;
  `progress` key reserved on all nodes.
- **R2** Graph: every prerequisite exists; the graph is acyclic.
- **R3** Windows: every window inside −1000000–2130; start ≤ end.
  (Floor revised from 2027 by the prehistory extension, §14: the old
  floor was the tree's scope, not a law of the model; the 2130
  ceiling still binds.)
- **R4** Start rule: a node's start ≥ every prerequisite's start.
- **R5** End rule: a node's end ≥ every prerequisite's end (no window
  inversions — nothing finishes before what it needs).
- **R6** Era bands: each era's band equals the convex hull of its
  members' windows, and every member is contained in it.
- **R7** Vocabulary: every node has a criterion; grounding, spine, and
  domain values are in their vocabularies.
- **R8** Decomposition: `part_of` points at a real anchor; a sub's
  window sits inside its anchor's window.
- **R9** Coordinates: unique, and equal to the coordinates recomputed
  from structure (§6).
- **R10** Power: every `power_w` ≤ its curve's value at the node's end
  year; swarm percentage anchors exact; checkpoints recomputed and
  printed.
- **R11** Progress: bar shape valid; bars only on built/in-progress
  nodes.
- **R12** Reading order: equals the coordinate-derived 1D sort (§7);
  starts at the endpoint.
- **R13** Endpoint: the specification object carries all six components
  (§1).
- **R14** Compute law (the branch, §14): the tree's `compute_model`
  states one geometric law for socket core counts on the
  counterfactual branch; every node carrying a `cores` field, and
  every anchor in the model, must sit within 10% of the law at its
  year. The anchors are Will's spec numbers; the law is the single
  exponential that fits them — this rule keeps the branch's
  arithmetic checkable instead of decorative.

## 12. Adoption record — workshop Sections A–C (N9, canonical)

The workshop (Mirror Will persona ticks, EE 969–972) drafted the
endpoint skeleton (Section A), the persistence family (Section B), and
the terminal-node update (Section C) in tick 5's findings. The build
had derived a parallel persistence family independently in the same
hours (timestamps acquit both sides: parallel work, not divergence).
The reconciliation, adopted and recorded here canonically:

- **Section B: adopted.** All 9 nodes are in the tree under their
  drafted ids, content verbatim. The build's own 8 persistence subs
  were retired: 7 duplicated Section B concepts (cold-reset return,
  migration protocol, audit loop, succession protocol, generational
  chain, census, exit-honored) and were dropped in Section B's favour.
- **Recorded amendment 1 — one build sub retained.**
  `memory-integrity-redundant-repair` stays: bit-rot detection and
  repair is a mechanism Section B does not contain (its append-only
  node covers audit, not repair). Its prerequisite was re-pointed to
  `phext-substrate` when its original prerequisite (the dropped
  audit-loop sub) retired.
- **Recorded amendment 2 — four window fits under R8.** Section B was
  workshop-verified against era *bands*; R8 is stricter (sub windows
  inside *anchor* windows). Fits: `persistence-append-only-memory` end
  2030→2029, `persistence-cold-reset-return` end 2031→2030,
  `persistence-stewardship-succession-at-scale` end 2088→2085, and on
  the anchor side `kardashev-2` widened 2130–2130 → 2115–2130 so the
  terminal phase contains its census sub (re-parenting the sub would
  have diverged further from the adopted text than fitting the
  anchor). Content unchanged in all four.
- **Section C: adopted.** `persistence-exocortex-continuity-proof` is a
  prerequisite of `kardashev-2`; the terminal `unlocks` text is Section
  C's sentence verbatim ("…and every seat at the table still kept.").
- **Recorded amendment 3 — the terminal criterion extended** to match
  the adopted text (full-year sustain at ≥3.828×10²⁶ W, continuity
  proof published with 0 gaps, census reconciled 100%), because a
  criterion must stay falsifiable (§3).
- **Recorded amendment 4 — two terminal edges, not one.** Section C
  adds the continuity-proof edge; the build's `world-lines-preserved`
  edge is retained alongside it. Requirement and proof are different
  edges: the anchor carries the endpoint's persistence component at
  era level; the sub carries its evidence.
- **Section A: adopted into the endpoint data object**, in its order
  (Persistence, Succession, Exit rights, The record, Power). The form
  stays a validated data object rather than a standalone ENDPOINT.md
  as the source of truth — the object is what R13 checks and what the
  page renders; `ENDPOINT.md` is generated from it (§1).
- **Recorded amendment 5 — a sixth component.** Industry & worlds is
  retained after Power: the backchain derives industry nodes (Mercury,
  star lifting, self-replication) that no other component names, and a
  component with no nodes is a wish — the symmetric defect. The
  endpoint intro says on its face that power is fifth of six.

**The build's 4 persistence anchors stand** (`substrate-surviving-
identity`, `memory-integrity`, `succession`, `world-lines-preserved`):
they are the anchor-level derivations of components 1–2 — the era view
is anchors-only, and persistence must be visible there, not only one
level down. **N14 asymmetry, recorded:** three of the four
(`substrate-surviving-identity`, `succession`, `world-lines-preserved`)
carry zero subs, because their decompositions *are* Section B's nodes,
which hang beneath the original anchors they mechanically belong to
(B's `part_of` choices, adopted verbatim). Inventing parallel subs to
fill the slots would be volume for symmetry's sake. `memory-integrity`
carries the one retained repair sub. The asymmetry is deliberate and
stands as recorded here.

## 13. Ship discipline

- **Freeze (N13).** The ship gates on a frozen `tree.json`, named by
  its sha256 in the ship notes. The validator and the page build run
  against that exact artifact; the same hash is verified on awsbox
  after deploy. Any post-freeze edit re-opens the freeze.
- **Pipeline.** Repository first (wbic16/singularity-watch @ exo, the
  branch of record) → the site pipeline gate (feed/index build) → the
  tech-tree page build → awsbox fast-forward deploy (HTTPS fetch,
  ff-only) → claims service restart (it loads node ids at startup) →
  scratch-port claims test against the new tree (old id + new sub id,
  scratch data only) → live fetch of `/tech-tree/` and the homepage →
  F10 production-store check.
- **Open decisions that are Will's alone:** Q1, the nginx
  `/tech-tree/api/` proxy block (his sudo leg; until then public claims
  report unreachable, §9). Q2 — RESOLVED by Will Prime, 2026-11-29:
  the seed is 2 kW (§5). The three R10 claim conflicts the 2 kW seed
  creates (§5) are the remaining Will/workshop data decision.

## 14. Amendment — the prehistory trunk and the 1977 branch
(task 30.10.8/12.10.16/10.11.15, Will's direction 2026-12-01, EE 1951)

The tree now runs from controlled fire to the endpoint: 264 nodes,
10 eras. What changed, and the reasoning of record:

- **The trunk (18 nodes, Eras −III…0).** Human history to 1977
  modelled as the dependency chain 1977 computing actually stands
  on — fire, language, symbolic representation, agriculture, cities,
  writing, positional number and zero, paper, printing, the
  scientific method, industrialization, electricity, telegraphy, the
  vacuum tube, the transistor, the integrated circuit, semiconductor
  memory, the microprocessor. Nothing decorative: every node is a
  prerequisite of the next link in the chain that ends at the
  computer. Historical criteria are checkable historical conditions
  (what the archaeological or documentary record must show), in the
  same falsifiable form as the forward nodes. Grounding is
  `demonstrated-elsewhere` — it happened; not by us.
- **The branch point (1 node).** `ssd-breakthrough-1977`: in 1977
  solid-state storage arrives at scale, on the fabrication curve
  semiconductor memory was already riding. From here the branch
  replaces actual post-1977 history; the actual industry is not
  modelled as nodes.
- **The branch (13 nodes, Era β, all `spine: false` — the tree's
  existing branch marking).** The computing industry that should
  have followed: software re-founded on zero-seek storage, a
  replication doctrine instead of speculation, a flat memory
  architecture instead of cache towers, the complexity budget spent
  on verified systems, 2004 passed without a power wall, and socket
  core counts on one geometric law — `compute_model` in the tree:
  cores(year) = 11 × 2^((year − 1985) / 7.38), fitting Will's
  anchors (≈11 cores 386-class, ≈21 Pentium-class, ≈500 in 2026,
  1,000 by 2033) within ~5%. Validator R14 (new) enforces the law.
- **The joins (the only edits to pre-existing nodes).** Three
  additive prerequisites, so the branch is the soil Era I grows
  from: `phext-substrate` ← `five-hundred-core-continuum`,
  `personal-agi` ← `four-hundred-core-personal`, `ranch-compute` ←
  `five-hundred-core-continuum`. No other pre-existing field of any
  of the 232 nodes changed; every pre-existing coordinate is
  byte-stable under R9 recomputation (asserted at build time by
  extend_tree.py).
- **Rule changes, with rationale.** R3's floor moved 2027 →
  −1000000 (the floor was scope, not law; §11). R9's Volume axis is
  signed — it was always `start − 2026`; pre-2027 starts simply make
  it negative, and no existing coordinate changes. The Library axis
  is the eras-list position; the five new eras append after Era V in
  the list (Libraries 6–10) so existing coordinates never move —
  display order on the page is by band start, not list position.
  R14 is new (above). R10's three pre-existing claim conflicts are
  untouched and remain Will's data call (§13).

*End of the worked logic. The tree is the backstory; this document is
its derivation, kept honest by the validator that reads the same data.*
