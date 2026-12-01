#!/usr/bin/env python3
"""Build the Kardashev 2.0 Tech Tree page (Civ III lineage, now one plane).

Reads tree.json (the prehistory successor of the 2 kW tree, sha256
1e050edb…, asserted; the 2 kW tree d6553d63… is its parent — the
extension adds the trunk, the 1977 branch point, and the branch,
and three additive prereq joins, and leaves every pre-existing
node's coordinate byte-stable) and layout.json
(from layout_plane.py — single-plane tile placement as data alongside
the graph, the graph itself untouched) and writes page-civ/index.html:

- ONE plane holding all ten eras: the 82 anchors as TILES in bands
  of equivalent complexity (columns = dependency depth over the full
  anchor graph), tracking left -> right from the foundations to the
  endpoint, row-ordered by barycenter against their prerequisite
  neighbours so related technologies sit adjacent;
- every prerequisite arrow drawn tile->tile on the plane (134 edges,
  in-era and cross-era alike; SVG in world coordinates);
- one zoom/pan viewport over the plane; era buttons fly the camera
  to an era's stretch of it;
- tile click opens a detail drawer: full criterion, coordinate,
  unlocks, prereqs/dependents (clickable), the anchor's decomposition
  subs, and the evidence-claim form for the node (and each sub).
- endpoint, quantified-spine, and 1D backstory sections carried over
  from the frozen page build; claims mechanics unchanged (fetch
  /tech-tree/api/claims, POST /tech-tree/api/claim, claim data rendered
  with textContent only).

Synthesis pass (2026-11-29, Will: "synthesize and enhance - best of
both worlds"): the tile tree and the 1D scroll are cross-linked into
one instrument — tiles and drawer entries jump to the node's scroll
entry (highlighted), scroll entries carry a "Show on tree" jump back,
sub-steps render indented in the scroll under their reading position
with their anchor named, anchors list their steps-beneath as scroll
links, and one search box filters/highlights both views at once.
This pass also fixes a defect found in the EE 1450 ship: build_civ.py
never substituted __PAGE_JS__ into the template, so the shipped page's
script block ended at the literal placeholder — no era tabs, arrows,
drawer, claims, or jump ever ran on the live page (verified in the
shipped bytes: 0 addEventListener, 0 fetch). The substitution is now
made, restoring the designed interactivity; the static rendering is
unchanged, so nothing a no-JS reader saw is lost.

Viewport pass (2026-11-29, Will: "needs 2D zoom / pan for a viewport
into the singularity's plan"): each era panel becomes a viewport — a
clipped frame holding ONE world layer (tile stage + arrow SVG) that a
single CSS transform (translate + scale) moves as a unit, so tiles
and arrows stay in register at every zoom. Tiles get a uniform cell
height (TILE_H, estimated per tile at build time from content and
asserted to fit), which makes every tile's world rectangle a pure
function of the layout data: x = PAD + (col-1)*(TILE_W+GAP_X),
y = PAD + (row-1)*(TILE_H+GAP_Y). Arrows are drawn once, in world
coordinates, from that derivation — never measured from the live DOM
— with stroke widths compensated in JS (--sw/--swh custom properties)
so lines and arrowheads hold a constant screen width at every zoom.
Interactions: drag/pinch/wheel pan+zoom toward the cursor, on-screen
+/−/Fit/1:1 controls, arrow-key pan, 0 reset. "Show on tree", search
jumps, cross-era chips, and deep links drive the camera so the
selected tile lands centered in its era's viewport. The viewport is
an enhancement layer: without JS the page renders exactly the static
grid + scroll it did before (the .vp-live class, added by the page
script per panel as it initializes, is what turns clipping and
transforms on).

Single-plane pass (2026-11-29, Will: "too tall - flow all eras into
one view that tracks left to right in bands of equivalent
complexity"): the five stacked era viewports are replaced by ONE
viewport over ONE world plane. Columns are dependency depth over the
FULL anchor graph (layout_plane.py — the bands of equivalent
complexity), so the plan tracks left -> right from the foundations to
the Kardashev endpoint; eras flow across the bands and are carried as
tile chips, axis range bars, and camera jump buttons instead of
separate panels. Every anchor prerequisite edge is now drawn (93:
the 48 in-era plus the 45 cross-era that used to ride tiles as
chips — the chips retire; the drawer's Depends-on/Required-by links
keep the same information one click away). Tiles are uniform
248x304 cells (cross-chip removal shrank the worst tile's estimated
content to ~287px), placed absolutely at world coordinates that are
a pure function of layout.json. The plane is 4324x2392 — wide and
comparatively short, where the stacked era worlds were tall. The
static leg is unchanged in spirit: without JS the plane renders as
one wide readable grid the page can scroll horizontally.

Era-frame fix pass (2026-11-29, EE 1550; coordinator's live browser
pass over the single-plane build): two residual defects. FIX-1 —
era jumps centered on the tiles' centroid at max(camera, 0.55);
Era III's extent (1640 world units tall, centroid 56 units above
its center) settled with its top row clipped at the frame's top
edge. Era jumps now FRAME the era: scale and center are computed
from the era's full tile extent (min/max over the layout data), so
the whole extent lands inside the frame with padding. FIX-2 — the
era buttons' active highlight was set only by era jumps and Fit,
so it went stale after 1:1 and after cross-era focus jumps. The
highlight now names the camera's current targeted subject and is
synced on era jumps, fits, 1:1 (the first tile's era), and focus
jumps (the focused tile's era); free drag/wheel/zoom leave it
standing. Layout and tree data untouched.
"""
import hashlib
import html
import json
import time
from pathlib import Path

import build_page  # theme_blocks + fmt_w (its main() is __main__-guarded)

HERE = Path(__file__).resolve().parent
OUT = HERE / "page-civ" / "index.html"
# The frozen graph the retired per-era layout (layout_civ.py) was
# computed over; the single-plane layout (layout_plane.py) is computed
# over the successor below, whose graph is identical in content.
FROZEN_SHA = "b8406ab2280b521d4d30aaeb83ad0390edd6f2ae83450f2512983ae83ca2cba5"
# Successor to the freeze: identical graph, power_model seed changed
# 4 kW -> 2 kW by Will Prime's directed decision (2026-11-29 01:04 CST,
# "Pick 2 kilowatts as the 2027 baseline."), applied by apply_seed.py.
# Predecessor: FROZEN_SHA. See SHIP-RECORD.md.
# Prehistory successor (task 30.10.8/12.10.16/10.11.15, EE 1951):
# extend_tree.py derives this tree from the 2 kW successor — trunk,
# 1977 branch point, branch, three additive joins; every pre-existing
# coordinate asserted byte-stable in the derivation.
TREE_SHA = "1e050edb7e9cb631e4f37e50a9302df38f15da09bd6c1474b474342a88849a75"
ROMAN = {"era-1": "I", "era-2": "II", "era-3": "III", "era-4": "IV",
         "era-5": "V", "era-h1": "−III", "era-h2": "−II",
         "era-h3": "−I", "era-0": "0", "era-b": "β"}


def ee_now():
    return (int(time.time()) - 1795327200) // 420 + 1


def fmt_year(y):
    return f"{-y:,} BCE" if y < 0 else f"{y}"


def window_s(n):
    s, e = n["start"], n["end"]
    if s == e:
        return fmt_year(s)
    if s < 0 and e < 0:
        return f"{-s:,}–{-e:,} BCE"
    if s < 0:
        return f"{fmt_year(s)}–{e}"
    return f"{s}–{e}"


def main():
    raw = (HERE / "tree.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == TREE_SHA, "tree.json not the successor"
    tree = json.loads(raw)
    layout = json.loads((HERE / "layout.json").read_text())
    # Single-plane layout, computed by layout_plane.py over THIS tree
    # (the successor's graph; only power_model differs from the freeze).
    assert layout["model"] == "single-plane", "layout.json is not the single-plane layout"
    assert layout["source_tree_sha256"] == TREE_SHA
    assert len(layout["edges"]) == len(layout["edges_in"]) + \
        len(layout["edges_cross"]), "layout edge partition broken"
    nodes = tree["nodes"]
    by_id = {n["id"]: n for n in nodes}
    dependents = {n["id"]: [] for n in nodes}
    for n in nodes:
        for p in n["prereqs"]:
            dependents[p].append(n["id"])
    tiles = layout["tiles"]

    # ---- cell metrics come from the layout data itself: uniform tiles
    # make every tile's world rectangle a pure function of layout.json.
    M = layout["metrics"]
    TILE_W, TILE_H = M["tileW"], M["tileH"]
    GAP_X, GAP_Y, PAD, AXIS_H = M["gapX"], M["gapY"], M["pad"], M["axisH"]
    WORLD = layout["world"]

    def est_tile_h(n):
        """Conservative rendered-height estimate (px) for one tile's
        content under the page's CSS, used to prove TILE_H fits.
        (Cross-era chips retired in the single-plane pass — every edge
        is drawn now — and an era chip joins the chips row.)"""
        import math
        subs = [s for s in nodes if s.get("part_of") == n["id"]]
        head = 26 * max(1, math.ceil(len(n["name"]) / 16))
        unl = 7 + 22.5 * min(4, max(1, math.ceil(len(n["unlocks"]) / 29)))
        cw = len(n["grounding"]) * 6.5 + 22 + (55 if n["spine"] else 72)
        cw += len(f"Era {ROMAN[n['era']]}") * 6.5 + 22
        if n.get("power_w"):
            cw += len(build_page.fmt_w(n["power_w"])) * 6.5 + 22
        if n.get("progress"):
            cw += 95
        chips = 5 + 25 * max(1, math.ceil(cw / 215))
        sub = 23 if subs else 0
        return 24 + head + unl + chips + sub + 32

    for n in nodes:
        if not n.get("part_of"):
            est = est_tile_h(n)
            assert est <= TILE_H - 8, f"tile {n['id']} est {est}px exceeds cell {TILE_H}px"

    def esc(s):
        return html.escape(str(s))

    def chips_for(n):
        chips = [f'<span class="chip era">Era {ROMAN[n["era"]]}</span>',
                 f'<span class="chip ground-{n["grounding"]}">{n["grounding"]}</span>',
                 f'<span class="chip {"spine" if n["spine"] else "branch"}">'
                 f'{"spine" if n["spine"] else "branch"}</span>']
        if n.get("power_w"):
            chips.append(f'<span class="chip power">{build_page.fmt_w(n["power_w"])}</span>')
        if n.get("progress"):
            chips.append(f'<span class="chip prog">{n["progress"]["pct"]}% built</span>')
        return " ".join(chips)

    def tile(n):
        t = tiles[n["id"]]
        subs = [s for s in nodes if s.get("part_of") == n["id"]]
        subnote = f'<div class="subnote">{len(subs)} steps beneath ▸</div>' if subs else ""
        return f"""<article class="tile" id="node-{n['id']}" data-node="{n['id']}"
  style="left:{t['x']}px;top:{t['y']}px" tabindex="0" role="button"
  aria-label="{esc(n['name'])}">
  <div class="tilehead"><h3>{esc(n['name'])}</h3><span class="window">{window_s(n)}</span></div>
  <p class="unlocks">{esc(n['unlocks'])}</p>
  <p class="chips">{chips_for(n)}</p>{subnote}
  <button type="button" class="scrollbtn" data-scrolljump="{n['id']}"
    title="Jump to this step's entry in the 1D scroll below">Read in the scroll ↓</button>
  <span class="claimdot" data-claimdot="{n['id']}" hidden>● claimed</span>
</article>"""

    # ---- the single plane: band shading + depth labels + era range
    # bars live in the axis strip at the top of the world; tiles sit at
    # their layout coordinates beneath it.
    ww, wh = WORLD["w"], WORLD["h"]
    axis = []
    for b in layout["bands"]:
        if b["depth"] % 2 == 0:
            axis.append(f'<div class="bandshade" style="left:{b["x"]}px;'
                        f'width:{b["w"]}px"></div>')
        axis.append(f'<div class="bandlabel" style="left:{b["x"]}px;'
                    f'width:{b["w"]}px;top:{PAD + AXIS_H - 18}px">'
                    f'depth {b["depth"]}</div>')
    # Era display order is chronological (by band start), not the
    # eras-list order — the list appends new eras so existing Library
    # indices never move (LOGIC.md SS14); the page reads time forward.
    for i, era in enumerate(sorted(tree["eras"], key=lambda e: e["start"])):
        e = layout["eras"][era["id"]]
        top = PAD + 2 + (i % 2) * 24
        axis.append(f'<div class="erabar" style="left:{e["x0"]}px;top:{top}px;'
                    f'width:{e["x1"] - e["x0"]}px">Era {ROMAN[era["id"]]} · '
                    f'{esc(era["window"])} · {e["count"]} steps</div>')
    mem = [n for n in nodes if not n.get("part_of")]
    mem.sort(key=lambda n: (tiles[n["id"]]["x"], tiles[n["id"]]["y"]))
    panels = [f"""<section class="plane" id="plane">
<div class="sechead"><div class="eyebrow">THE PLAN — ONE PLANE, LEFT → RIGHT</div>
<h2>Foundations at the left, the endpoint at the right</h2></div>
<p class="note">Every era flows into this one view. Columns are bands of equivalent
complexity — dependency depth over the whole tree — so the plan tracks left → right
from the foundations (depth 0) to the Kardashev endpoint (depth {layout['depth_max']}).
The bars at the top show where each era lives along that climb; every prerequisite
arrow is drawn, within eras and across them alike. Drag to pan, scroll or pinch to
zoom; the era buttons above fly the camera to that era's stretch of the plane, and
Fit frames the whole plan at once.</p>
<div class="viewport" data-viewport="plane" tabindex="0"
  aria-label="Plan viewport — drag to pan, scroll to zoom, arrow keys pan, 0 fits the plan">
<div class="world" data-world="plane" style="width:{ww}px;height:{wh}px">
<div class="stage" data-stage="plane" style="width:{ww}px;height:{wh}px">
{''.join(axis)}
<svg class="arrows" data-arrows="plane" width="{ww}" height="{wh}"
  viewBox="0 0 {ww} {wh}" aria-hidden="true"></svg>
{''.join(tile(n) for n in mem)}
</div></div>
<div class="vcontrols" data-vcontrols="plane">
<button type="button" data-vp="zin" aria-label="Zoom in">+</button>
<button type="button" data-vp="zout" aria-label="Zoom out">−</button>
<button type="button" data-vp="fit" aria-label="Fit the whole plan in the viewport">Fit</button>
<button type="button" data-vp="reset" aria-label="Full size (1:1), centered on the first tile">1:1</button>
</div>
<div class="vhint">Drag to pan · scroll to zoom · arrow keys pan · +/− zoom · 0 fits the plan · 1:1 = full size at the first tile</div>
</div>
</section>"""]

    tabs = '<button type="button" class="eratab on" data-plan-fit>Whole plan — fit</button>'
    tabs += "".join(
        f'<button type="button" class="eratab" data-era-jump="{e["id"]}">'
        f'Era {ROMAN[e["id"]]} · {esc(e["window"])}</button>'
        for e in sorted(tree["eras"], key=lambda e: e["start"]))

    # ---- endpoint + spine + 1D sections (carried from the frozen build)
    ep = tree["endpoint"]
    ep_cards = "".join(
        f'<div class="epcard"><h3>{esc(c["title"])}</h3><p>{esc(c["text"])}</p></div>'
        for c in ep["components"])
    endpoint_html = f"""<section class="endpoint">
<div class="sechead"><div class="eyebrow">2130 — THE ENDPOINT</div>
<h2>{esc(ep['title'])}</h2></div>
<p class="note">{esc(ep['intro'])}</p>
<div class="epgrid">{ep_cards}</div></section>"""
    pm = tree["power_model"]
    ex, civ = pm["exocortex"], pm["civilization"]
    ck = " · ".join(f"{c['year']}: {esc(c['label'])}" for c in ex["checkpoints"])
    spine_html = f"""<section class="spinesection">
<div class="sechead"><div class="eyebrow">THE QUANTIFIED SPINE</div>
<h2>Three curves, printed with their arithmetic</h2></div>
<p><strong>Exocortex curve.</strong> Seed: {ex['seed_w']:,} W in {ex['seed_year']} —
{esc(ex['seed_basis'])}</p>
<p>Growth +0.137% per day (doubling every 506 days). Checkpoints a stranger can audit: {ck}.
Kardashev K = (log₁₀ P − 6) / 10.</p>
<p><strong>Civilization curve.</strong> {esc(civ['basis'])}</p>
<p><strong>Swarm schedule.</strong> {esc(pm['swarm']['basis'])}</p>
<p class="note">Solar luminosity: 3.828×10²⁶ W; 1% = 3.828×10²⁴ W; 10% = 3.828×10²⁵ W.</p>
<p><strong>Compute law (the branch).</strong> {esc(tree['compute_model']['law'])}
Anchors: {' · '.join(f"{a['year']}: {a['cores']} cores ({esc(a['class'])})" for a in tree['compute_model']['anchors'])}.
{esc(tree['compute_model']['basis'])}</p>
</section>"""
    entries = []
    for nid in tree["reading_order"]:
        n = by_id[nid]
        anchor = n.get("part_of") or nid
        cls = "oneline sub" if n.get("part_of") else "oneline"
        partof = ""
        if n.get("part_of"):
            a = by_id[n["part_of"]]
            partof = (f' <span class="partof">↳ beneath '
                      f'<a href="#line-{a["id"]}" data-linejump="{a["id"]}">'
                      f'{esc(a["name"])}</a></span>')
        beneath = ""
        subs = [s for s in nodes if s.get("part_of") == nid]
        if subs:
            links = " · ".join(
                f'<a href="#line-{s["id"]}" data-linejump="{s["id"]}">'
                f'{esc(s["name"])}</a>' for s in subs)
            beneath = (f'<div class="beneath">{len(subs)} steps beneath: '
                       f'{links}</div>')
        entries.append(
            f'<div class="{cls}" id="line-{nid}" data-line="{nid}">'
            f'<span class="coordsm">{n["coord"]}</span> '
            f'<a href="#node-{anchor}" data-jump="{nid}">{esc(n["name"])}</a>'
            f'<button type="button" class="treebtn" data-showtree="{nid}" '
            f'title="Turn the tree to this step\'s tile">Show on tree ▸</button>'
            f'{partof}<br>'
            f'<span class="onecrit">Done when: {esc(n["criterion"])}</span>'
            f'{beneath}</div>')
    oned_html = f"""<section class="oned">
<div class="sechead"><div class="eyebrow">THE 1D PROJECTION</div>
<h2>The backstory as one scroll</h2></div>
<p class="note">The whole tree flattened to a single reading — every one of the {len(nodes)} steps
with its coordinate and its falsifiable criterion, in the tree's reading order.
Steps that decompose an anchor are indented and tagged with the anchor they belong
to. “Show on tree” turns the tree above to the step's tile; every tile and detail
panel links back down to its entry here. The search box at the top filters both
views at once.</p>
{''.join(entries)}</section>"""

    data = {n["id"]: {
        "name": n["name"], "era": n["era"], "start": n["start"], "end": n["end"],
        "unlocks": n["unlocks"], "criterion": n["criterion"], "coord": n["coord"],
        "grounding": n["grounding"], "spine": n["spine"], "domain": n["domain"],
        "power_w": n.get("power_w"), "curve": n.get("curve"),
        "prereqs": n["prereqs"], "part_of": n.get("part_of"),
        "links": n.get("links") or [], "progress": n.get("progress"),
        "dependents": dependents[n["id"]],
        "subs": [s["id"] for s in nodes if s.get("part_of") == n["id"]],
    } for n in nodes}
    layout_js = {tid: {"era": t["era"], "x": t["x"], "y": t["y"],
                       "col": t["col"], "row": t["row"], "depth": t["depth"]}
                 for tid, t in tiles.items()}
    world_js = {"w": WORLD["w"], "h": WORLD["h"], "eras": layout["eras"]}
    metrics_js = {"tileW": TILE_W, "tileH": TILE_H, "gapX": GAP_X,
                  "gapY": GAP_Y, "pad": PAD, "axisH": AXIS_H}
    ee = ee_now()
    page = TEMPLATE.replace("__THEMES__", build_page.theme_blocks())
    page = page.replace("__SUBTITLE__", esc(tree["subtitle"]))
    page = page.replace("__TABS__", tabs)
    page = page.replace("__PANELS__", "".join(panels))
    page = page.replace("__ENDPOINT__", endpoint_html)
    page = page.replace("__SPINE__", spine_html)
    page = page.replace("__ONED__", oned_html)
    page = page.replace("__DATA_JSON__", json.dumps(data))
    page = page.replace("__EDGES_JSON__", json.dumps(layout["edges"]))
    page = page.replace("__LAYOUT_JSON__", json.dumps(layout_js))
    page = page.replace("__WORLD_JSON__", json.dumps(world_js))
    page = page.replace("__METRICS_JSON__", json.dumps(metrics_js))
    page = page.replace("__TILEH__", str(TILE_H))
    page = page.replace("__PAGE_JS__", PAGE_JS)
    page = page.replace("__EE__", str(ee))
    page = page.replace("__NNODES__", str(len(nodes)))
    page = page.replace("__NANCHORS__",
                        str(sum(1 for n in nodes if not n.get("part_of"))))
    page = page.replace("__NSUBS__",
                        str(sum(1 for n in nodes if n.get("part_of"))))
    page = page.replace("__NERAS__", str(len(tree["eras"])))
    # Placeholder check (the EE 1450 lesson): no template token may
    # survive into the shipped bytes, and the script must be real.
    for token in ("__THEMES__", "__SUBTITLE__", "__TABS__", "__PANELS__",
                  "__ENDPOINT__", "__SPINE__", "__ONED__", "__DATA_JSON__",
                  "__EDGES_JSON__", "__LAYOUT_JSON__", "__WORLD_JSON__",
                  "__METRICS_JSON__", "__TILEH__", "__PAGE_JS__", "__EE__",
                  "__NNODES__", "__NANCHORS__", "__NSUBS__", "__NERAS__"):
        assert token not in page, f"unsubstituted placeholder {token}"
    assert page.count("addEventListener") >= 10, "page script looks truncated"
    # Acceptance-fixture disciplines, asserted in the shipped bytes:
    # F1 — non-racy init (DOMContentLoaded + load safety net present);
    # F3 — no text selection on the world layer while dragging.
    assert "DOMContentLoaded" in page, "F1: init is not DOMContentLoaded-disciplined"
    assert "addEventListener('load'" in page, "F1: load safety net missing"
    assert "user-select:none" in page, "F3: world-layer user-select missing"
    # FIX-1/FIX-2 (EE 1550, the coordinator's live browser pass over
    # the single-plane build): era jumps frame the era's full extent
    # (no centroid centering at a fixed scale), and the era highlight
    # is synced on 1:1 and on focus jumps.
    assert "function frameRect" in page, "FIX-1: era framing missing"
    assert "ERA_RECT" in page, "FIX-1: era extents missing"
    assert "centerOn(E.cx, E.cy" not in page, "FIX-1: centroid jump remains"
    assert "Math.max(vp.cam.s, 0.55)" not in page, "FIX-1: fixed-scale jump remains"
    assert "markEra(n.era)" in page, "FIX-2: focus-jump highlight sync missing"
    assert "markEra(LAYOUT[FIRST_TILE].era)" in page, \
        "FIX-2: 1:1 highlight sync missing"
    # FIX-1 second pass (EE 1552): era jumps land instantly (the
    # animated transition was the composition step the EE 1550
    # simulation could not see), and framing is clamp-verified.
    assert "frameRect(r, false)" in page, "FIX-1b: era jump must land instantly"
    assert "frameRect(r, true)" not in page, "FIX-1b: animated era jump remains"
    assert "Clamp-verified" in page, "FIX-1b: clamp-verified framing missing"
    # FIX-1 third pass (EE 1553): the readable-jump floor — a jump
    # lands at max(full-extent scale, JUMP_MIN bounded by the width
    # fit), so a tall era's jump reads as framing, not as fit.
    assert "var JUMP_MIN = 0.6" in page, "FIX-1c: readable-jump floor missing"
    assert "if (s < sFloor) s = sFloor" in page, "FIX-1c: floor not applied"
    assert page.count('<div class="viewport" data-viewport=') == 1, \
        "viewport count != 1 (single plane)"
    # Counted on the button markup itself: the page script also
    # names the attribute (markEra's selector), so a bare
    # 'data-era-jump=' count would over-count.
    assert page.count('class="eratab" data-era-jump=') == len(tree["eras"]), \
        "era jump button count != era count"
    assert page.count('class="tile"') == \
        sum(1 for n in nodes if not n.get("part_of")), "tile count != anchors"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page)
    print(f"wrote {OUT} ({len(page)} bytes, {len(nodes)} nodes, "
          f"{len(tiles)} tiles, EE {ee})")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Kardashev 2.0 Tech Tree — Singularity Watch</title>
<meta name="description" content="The backstory of The Exocortex of 2130 as a tech tree on one plane: __NNODES__ steps in __NERAS__ eras flowing left to right in bands of equivalent complexity, every prerequisite arrow drawn, and community completion claims submitted with evidence.">
<script>
try { var t = localStorage.getItem('sw-theme');
  if (!t) t = window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', t);
} catch (e) {}
</script>
<style>
@font-face{ font-family:'Willbot'; src:url('/fonts/Willbot-rev14.woff2') format('woff2'); font-weight:400; }
@font-face{ font-family:'Emise'; src:url('/fonts/Emise.woff2') format('woff2'); font-weight:400; }
__THEMES__
* { box-sizing:border-box; }
body { margin:0; padding:36px 3vw 72px; background:var(--bg); color:var(--fg);
       font-family:'Emise', arial, helvetica, sans-serif; line-height:1.5; }
h1 { font-family:var(--headingfont); font-weight:400; font-size:3em; margin:.1em 0; }
h2 { font-family:var(--headingfont); font-weight:400; font-size:1.85em; margin:.1em 0; }
h3 { margin:0; font-size:1.08em; }
a { color:var(--link); } a:hover { color:var(--linkhover); }
.toprow { display:flex; justify-content:space-between; align-items:flex-start; gap:16px; flex-wrap:wrap; }
#theme-toggle { background:var(--input); color:var(--fg); border:1px solid var(--line);
  border-radius:999px; padding:6px 14px; cursor:pointer; font:inherit; }
.sub { color:var(--dim); max-width:60em; }
.eyebrow { color:var(--accent); letter-spacing:.12em; font-size:.85em; }
.sechead { margin-top:40px; border-bottom:2px solid var(--accent); padding-bottom:6px; }
.note { color:var(--dim); }
.dim { color:var(--dim); }
.cta { border:1px solid var(--accent); background:var(--ctabg); border-radius:10px; padding:16px 20px; }
.eratabs { display:flex; gap:8px; flex-wrap:wrap; margin:22px 0 4px; position:sticky; top:0;
  background:var(--bg); padding:10px 0; z-index:5; }
.eratab { background:var(--input); color:var(--fg); border:1px solid var(--line);
  border-radius:999px; padding:8px 16px; cursor:pointer; font:inherit; }
.eratab.on { background:var(--accent); color:var(--accentfg); border-color:var(--accent); font-weight:700; }
.viewport { overflow-x:auto; padding:6px 2px 14px; position:relative; }
.world { position:relative; user-select:none; -webkit-user-select:none; }
.plane.vp-live .viewport { overflow:hidden; height:min(76vh,760px); padding:0;
  border:1px solid var(--line); border-radius:12px; cursor:grab; touch-action:none; }
.plane.vp-live .viewport.grabbing { cursor:grabbing; }
.plane.vp-live .viewport:focus-visible { outline:2px solid var(--accent); outline-offset:2px; }
.plane.vp-live .world { position:absolute; left:0; top:0; transform-origin:0 0; will-change:transform; }
.world.anim { transition:transform .38s cubic-bezier(.2,.7,.25,1); }
.vcontrols { display:none; }
.plane.vp-live .vcontrols { display:flex; gap:6px; position:absolute; top:10px; right:10px; z-index:6; }
.vcontrols button { background:var(--input); color:var(--fg); border:1px solid var(--line);
  border-radius:8px; min-width:38px; height:38px; padding:0 10px; cursor:pointer; font:inherit; font-size:1.05em; }
.vcontrols button:hover { border-color:var(--accent); }
.vhint { display:none; }
.plane.vp-live .vhint { display:block; position:absolute; left:10px; bottom:8px; z-index:6;
  color:var(--dim); font-size:.82em; background:var(--bg); padding:2px 8px; border-radius:999px;
  border:1px solid var(--line); opacity:.92; pointer-events:none; }
.stage { position:relative; }
.bandshade { position:absolute; top:0; bottom:0; background:var(--ctabg); opacity:.45; }
.bandlabel { position:absolute; text-align:center; color:var(--dim); font-size:.78em;
  letter-spacing:.08em; }
.erabar { position:absolute; height:20px; border:1px solid var(--accent); border-radius:999px;
  color:var(--accent); font-size:.78em; line-height:20px; padding:0 10px; white-space:nowrap;
  overflow:hidden; background:var(--bg); opacity:.92; }
svg.arrows { position:absolute; inset:0; pointer-events:none; overflow:visible; }
svg.arrows path { fill:none; stroke:var(--dim); stroke-width:var(--sw,1.6); opacity:.55; }
svg.arrows path.cross { opacity:.34; }
svg.arrows path.hot { stroke:var(--accent); stroke-width:var(--swh,2.6); opacity:1; }
svg.arrows marker path { fill:var(--dim); stroke:none; }
.tile { border:1px solid var(--line); background:var(--panel); border-radius:10px;
  padding:12px 14px; width:248px; height:__TILEH__px; overflow:hidden;
  display:flex; flex-direction:column;
  cursor:pointer; position:absolute; z-index:1; }
.chip.era { border-color:var(--accent); color:var(--accent); }
.tile .scrollbtn { margin-top:auto; align-self:flex-start; }
.tile:hover { border-color:var(--accent); }
.tile.sel { outline:3px solid var(--accent); outline-offset:2px; }
.tile.claimed { border-color:var(--completed); }
.tile.flash { outline:3px solid var(--accent); outline-offset:2px; }
.tilehead { display:flex; justify-content:space-between; align-items:baseline; gap:8px; }
.window { color:var(--accent); font-weight:700; white-space:nowrap; font-size:.92em; }
.tile .unlocks { margin:.45em 0; font-size:.94em; display:-webkit-box; -webkit-line-clamp:4;
  -webkit-box-orient:vertical; overflow:hidden; }
.chips { margin:.3em 0; }
.chip { display:inline-block; border:1px solid var(--line); border-radius:999px;
  padding:1px 9px; font-size:.8em; margin:0 4px 3px 0; color:var(--dim); }
.chip.spine { border-color:var(--accent); color:var(--accent); font-weight:700; }
.chip.branch { border-style:dashed; }
.chip.power { color:var(--fg); }
.subnote { color:var(--dim); font-size:.85em; margin-top:.2em; }
.claimdot { color:var(--completed); font-size:.82em; font-weight:700; }
#drawer { border:2px solid var(--accent); background:var(--panel); border-radius:12px;
  padding:18px 22px; margin:18px 0; }
#drawer[hidden] { display:none; }
#drawer .coord { font-family:ui-monospace, monospace; color:var(--accent); font-size:1.05em; }
.coordsm { font-family:ui-monospace, monospace; font-size:.88em; color:var(--accent); }
.deps { color:var(--dim); margin:.3em 0; font-size:.95em; }
.subrow { border-top:1px dashed var(--line); padding:10px 0 4px; }
.subrow h4 { margin:0 0 .2em; font-size:1em; }
.badge { display:inline-block; background:var(--completed); color:var(--badgefg);
  border-radius:999px; padding:2px 10px; font-size:.85em; font-weight:700; }
.claims { margin:.5em 0; }
.claim { border-left:3px solid var(--completed); padding:2px 0 2px 10px; margin:.4em 0; }
.claim .who { font-weight:700; }
.claim .when { color:var(--dim); font-size:.9em; }
.claimbtn { background:var(--accent); color:var(--accentfg); border:0; border-radius:999px;
  padding:7px 16px; cursor:pointer; font:inherit; margin-top:.4em; }
.claimbtn.ghost { background:var(--input); color:var(--fg); border:1px solid var(--line); }
.claimform { margin-top:.6em; display:grid; gap:.5em; max-width:34em; }
.claimform[hidden] { display:none; }
.claimform label { display:grid; gap:.2em; font-size:.95em; color:var(--dim); }
.claimform input { background:var(--input); color:var(--fg); border:1px solid var(--line);
  border-radius:6px; padding:8px 10px; font:inherit; }
.claimmsg { color:var(--in_progress); }
.progress { border:1px solid var(--line); border-radius:8px; padding:10px 14px; margin:.6em 0; }
.bar { background:var(--input); border-radius:999px; height:14px; margin:.5em 0; overflow:hidden; }
.bar .fill { background:var(--accent); height:100%; border-radius:999px; }
.epgrid { display:grid; grid-template-columns:repeat(auto-fit, minmax(300px, 1fr)); gap:14px; }
.epcard { border:1px solid var(--line); background:var(--panel); border-radius:10px; padding:14px 18px; }
.oneline { margin:.55em 0; }
.oneline.sub { margin-left:2.2em; border-left:2px solid var(--line); padding-left:12px; }
.oneline.flashline { background:var(--ctabg); outline:2px solid var(--accent);
  border-radius:8px; padding:4px 8px; }
.oneline.hit { background:var(--ctabg); border-radius:8px; padding:4px 8px; }
.onecrit { color:var(--dim); font-size:.92em; }
.partof { color:var(--dim); font-size:.88em; }
.beneath { color:var(--dim); font-size:.9em; margin-top:.25em; }
.treebtn, .scrollbtn { background:var(--input); color:var(--fg); border:1px solid var(--line);
  border-radius:999px; padding:2px 10px; cursor:pointer; font:inherit; font-size:.82em; }
.treebtn { margin-left:8px; }
.scrollbtn { margin-top:.35em; }
.treebtn:hover, .scrollbtn:hover { border-color:var(--accent); }
.tile.dimmed { opacity:.16; }
.tile.hit { outline:3px solid var(--accent); outline-offset:2px; }
.jumprow { display:flex; gap:10px; flex-wrap:wrap; align-items:end; margin:.6em 0; }
.jumprow label { display:grid; gap:.2em; font-size:.9em; color:var(--dim); }
.jumprow input { background:var(--input); color:var(--fg); border:1px solid var(--line);
  border-radius:6px; padding:7px 9px; font:inherit; }
.jumprow button { background:var(--accent); color:var(--accentfg); border:0;
  border-radius:999px; padding:7px 14px; cursor:pointer; font:inherit; }
footer { margin-top:56px; color:var(--dim); border-top:1px solid var(--line); padding-top:14px; }
.stamp { color:var(--accent); font-weight:700; }
</style>
</head>
<body>
<header class="top">
  <div class="toprow"><div><div class="eyebrow">SINGULARITY WATCH</div>
  <h1>The Kardashev 2.0 Tech Tree</h1></div>
  <button id="theme-toggle" type="button" aria-label="Switch between light and dark theme">Light / Dark</button></div>
  <p class="sub">__SUBTITLE__</p>
  <p class="sub">One plane, read left → right: every era of the plan flows into a single
  view whose columns are bands of equivalent complexity — dependency depth over the whole
  tree — with the foundations at the left and the Kardashev endpoint at the far right.
  The plane is a viewport into the singularity's plan: drag to pan, scroll or pinch to
  zoom, use the +/−/Fit/1:1 controls or the arrow keys, jump to an era with the buttons
  above — and when you jump to a step from the scroll or the search, the camera moves so
  its tile is in front of you. Every prerequisite arrow is drawn, within eras and across
  them alike. Select any tile for its full record: criterion, coordinate, what it
  unlocks, and the steps beneath it. The same tree is printed in full below as one
  scroll — every step with its criterion — and the two views are one instrument: tiles
  and detail panels jump down to their scroll entries, scroll entries jump back up to
  their tiles, and the search box filters both views at once.</p>
  <p class="sub"><a href="/">← Singularity Watch</a> · <a href="/kardashev.html">Climb the Kardashev Ladder</a></p>
  <div class="cta"><strong>Claimed:</strong> <span id="claimed-count">…</span> of __NNODES__ steps
  claimed complete. <span class="note">Anyone may mark a step complete by submitting a
  claim with an evidence link — a URL to a verifiable result. Claims are shown as
  submitted, with their evidence; they are community claims, not editorially verified fact.</span>
  <span class="note" id="claims-state"></span></div>
  <div class="jumprow">
    <label>Jump to coordinate or step id
      <input id="jump-input" size="26" placeholder="1.1.1/14.1.2/1.3.17" autocomplete="off"></label>
    <button type="button" id="jump-btn">Jump</button>
    <span class="note" id="jump-msg" role="status"></span>
  </div>
  <div class="jumprow">
    <label>Search both views — tiles and scroll
      <input id="search-input" size="26" placeholder="name, coordinate, or word" autocomplete="off"></label>
    <button type="button" id="search-clear">Clear</button>
    <span class="note" id="search-msg" role="status"></span>
  </div>
</header>

<nav class="eratabs" id="eratabs">__TABS__</nav>

<aside id="drawer" hidden></aside>

__PANELS__

__ENDPOINT__

__SPINE__

__ONED__

<footer>The Kardashev 2.0 Tech Tree — Singularity Watch. Tiles are the tree's __NANCHORS__ anchor
steps, laid out on one plane in bands of equivalent complexity (dependency depth);
each anchor's decomposition (__NSUBS__ further steps, __NNODES__ in all) opens in its detail
panel and is printed, indented under its reading position, in the one-scroll projection
below the tree. The two views are cross-linked: every tile reaches its scroll entry,
every scroll entry reaches its tile, and one search covers both. Completion claims are submitted by visitors with evidence links and are stored as
claims, not verdicts. The tree's data, validator, layout data, and worked logic live in the
singularity-watch repository (tech-tree/).
<span class="stamp">One-plane layout · EE __EE__</span> · <a href="/">Back to Singularity Watch</a>.</footer>

<script>
"use strict";
var DATA = __DATA_JSON__;
var EDGES = __EDGES_JSON__;
var LAYOUT = __LAYOUT_JSON__;
var WORLD = __WORLD_JSON__;
var METRICS = __METRICS_JSON__;
__PAGE_JS__
</script>
</body>
</html>
"""

PAGE_JS = r"""
// ---------- theme (shared 'sw-theme' key with the rest of the site)
document.getElementById('theme-toggle').addEventListener('click', function () {
  var cur = document.documentElement.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
  document.documentElement.setAttribute('data-theme', cur);
  try { localStorage.setItem('sw-theme', cur); } catch (e) {}
});

// ---------- helpers
function $(sel, root) { return (root || document).querySelector(sel); }
function $all(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
var ROMAN = { 'era-1': 'I', 'era-2': 'II', 'era-3': 'III', 'era-4': 'IV', 'era-5': 'V' };
function fmtY(y) { return y < 0 ? (-y).toLocaleString('en-US') + ' BCE' : String(y); }
function win(n) {
  if (n.start === n.end) return fmtY(n.start);
  if (n.start < 0 && n.end < 0)
    return (-n.start).toLocaleString('en-US') + '–' + (-n.end).toLocaleString('en-US') + ' BCE';
  if (n.start < 0) return fmtY(n.start) + '–' + n.end;
  return n.start + '–' + n.end;
}

// ---------- era jumps: one plane, so the era buttons fly the camera
// to that era's stretch of the plane. A jump FRAMES its era: the
// era's full column span sits inside the frame with padding,
// centered on the extent's center, at a scale that reads as being
// AT the era (the readable-jump floor in frameRect — fitting the
// full extent alone lands the tall eras at whole-plan scale; see
// frameRect's note). (The EE 1548 jump centered on the tiles'
// centroid at max(camera, 0.55) instead: the centroid is not the
// extent's center — Era III's is 56 world units above it — and an
// era's extent at 0.55 can be taller than the frame — Era III's is
// 1640 world units = 902 screen px — so its top row settled
// clipped at the frame's top edge, headings cut. Found by the
// coordinator's live browser pass, EE 1550.)
// Era extents are a pure function of the layout data, like tile
// rectangles: min/max over the era's tiles.
var ERA_RECT = {};
for (var ek in LAYOUT) {
  var EL = LAYOUT[ek];
  var ER = ERA_RECT[EL.era] || (ERA_RECT[EL.era] =
    { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity });
  if (EL.x < ER.x0) ER.x0 = EL.x;
  if (EL.y < ER.y0) ER.y0 = EL.y;
  if (EL.x + METRICS.tileW > ER.x1) ER.x1 = EL.x + METRICS.tileW;
  if (EL.y + METRICS.tileH > ER.y1) ER.y1 = EL.y + METRICS.tileH;
}
var FRAME_PAD = 28;   // screen px of breathing room around a framed extent
var JUMP_MIN = 0.6;   // readable-jump floor: focusTile's landing scale
function frameRect(r, animate) {
  if (!vp || !vp.el.clientWidth || !vp.el.clientHeight) return;
  ensureFit();
  var vw = vp.el.clientWidth, vh = vp.el.clientHeight;
  var sW = (vw - 2 * FRAME_PAD) / (r.x1 - r.x0);
  var s = Math.min(sW, (vh - 2 * FRAME_PAD) / (r.y1 - r.y0));
  s = Math.min(1, Math.max(VPMIN, s));   // framing never magnifies past 1:1
  // Readable-jump floor (EE 1553). Fitting a tall era's FULL extent
  // into a wide, short frame is height-bound: at desktop sizes the
  // full-extent scales for Eras I–IV are 0.30–0.54, at or barely
  // above whole-plan fit (0.31), so the settled view still showed
  // most of the plane and the jump did not read as framing the
  // era. The coordinator's real-client verification failed on
  // exactly that in three rounds (EE 1548/1550/1552) — while a
  // real-browser reproduction (headless Chromium, real input
  // events, the coordinator's own click sequence, EE 1553) proved
  // the full-extent camera was computed AND rendered exactly as
  // intended, every era, every time: live ERA_RECT identical to
  // the layout data, no exceptions, settled transform == camera
  // object from +50 ms on. The defect was in this framing intent,
  // not its execution. A jump now lands at the larger of the
  // full-extent scale and JUMP_MIN — the same 0.6 focusTile
  // raises a far-out selection jump to — but never past the width
  // fit, so the era's column span always sits inside the frame
  // with padding; a tall era's vertical overflow is centered
  // (equal crop above and below, a short pan away).
  var sFloor = Math.min(JUMP_MIN, sW);
  if (s < sFloor) s = sFloor;
  // Clamp-verified (EE 1552): applyCam runs every camera through
  // clampCam, whose job is keeping the plane reachable — never
  // reframing a targeted jump. Shrink the scale until the clamp is
  // a no-op on the centered candidate, so the settled camera is
  // exactly the framed intent at ANY frame size, not merely the
  // sizes the simulation has tested.
  var cx = (r.x0 + r.x1) / 2, cy = (r.y0 + r.y1) / 2;
  for (var i = 0; i < 24; i++) {
    var cand = { s: s, tx: vw / 2 - cx * s, ty: vh / 2 - cy * s };
    var cl = clampCam({ s: cand.s, tx: cand.tx, ty: cand.ty });
    if (cl.s === cand.s && cl.tx === cand.tx && cl.ty === cand.ty) break;
    if (s <= VPMIN) break;
    s *= 0.98;
  }
  centerOn(cx, cy, s, animate);
}
// The .eratab highlight names the camera's current targeted subject.
// It is set by every targeted camera move — an era jump (that era),
// a whole-plan fit (the Fit tab), 1:1 (the first tile's era), and a
// focus jump (the focused tile's era) — and left standing by free
// drag/wheel/zoom, which do not retarget the subject. (EE 1548 set
// it only on era jumps and Fit, so it went stale: after 1:1 or a
// cross-era focus jump, the previously jumped era stayed lit.)
function markNav(btn) {
  $all('.eratab').forEach(function (b) { b.classList.toggle('on', b === btn); });
}
function markEra(era) {
  markNav(document.querySelector('[data-era-jump="' + era + '"]'));
}
function jumpToEra(era, btn) {
  var r = ERA_RECT[era];
  if (!r || !vp) return;
  // Land instantly, never animated (EE 1552; kept in EE 1553).
  // The EE 1552 pass attributed the coordinator's mid-flight
  // readings to the 0.38s .anim transition; the EE 1553
  // real-browser reproduction — clicks dispatched as real input
  // events, including 250 ms after an animated fit, with the
  // computed transform sampled from +50 ms — did NOT reproduce
  // that: an instant jump snaps correctly even mid-transition,
  // and the settled state equalled the camera object in every
  // trial. Instant landing stays (the rendered state and the
  // camera object are one state, as with focusTile), but the
  // record should not keep a disproven cause: the recurring
  // failure was the framing intent — see frameRect's EE 1553
  // note.
  frameRect(r, false);
  if (btn) markNav(btn);
}
$all('[data-era-jump]').forEach(function (b) {
  b.addEventListener('click', function () { jumpToEra(b.getAttribute('data-era-jump'), b); });
});
$all('[data-plan-fit]').forEach(function (b) {
  b.addEventListener('click', function () { fitCam(true); markNav(b); });
});

// ---------- world geometry: tile rectangles from the layout data alone.
// Tiles are uniform cells, so a tile's world rectangle is a pure function
// of its (col, row) — no DOM measurement anywhere, which is what lets the
// arrows be drawn once, in world coordinates, and stay in register with
// the tiles under any camera transform.
function tileRect(id) {
  var L = LAYOUT[id];
  if (!L) return null;
  return { era: L.era, x: L.x, y: L.y, w: METRICS.tileW, h: METRICS.tileH };
}

// ---------- prerequisite arrows: ALL 93 anchor edges (in-era and
// cross-era alike), drawn once in world coordinates on the one plane.
// Depth strictly increases along every edge, so every arrow runs
// left -> right; cross-era arrows ride fainter than in-era ones.
var SVGNS = 'http://www.w3.org/2000/svg';
function drawArrows() {
  var svg = document.querySelector('[data-arrows="plane"]');
  if (!svg) return;
  while (svg.firstChild) svg.removeChild(svg.firstChild);
  svg.setAttribute('width', WORLD.w);
  svg.setAttribute('height', WORLD.h);
  svg.setAttribute('viewBox', '0 0 ' + WORLD.w + ' ' + WORLD.h);
  var defs = document.createElementNS(SVGNS, 'defs');
  var marker = document.createElementNS(SVGNS, 'marker');
  marker.setAttribute('id', 'ah');
  marker.setAttribute('viewBox', '0 0 10 10');
  marker.setAttribute('refX', '9'); marker.setAttribute('refY', '5');
  marker.setAttribute('markerWidth', '7'); marker.setAttribute('markerHeight', '7');
  marker.setAttribute('orient', 'auto-start-reverse');
  var mp = document.createElementNS(SVGNS, 'path');
  mp.setAttribute('d', 'M0,0 L10,5 L0,10 z');
  mp.setAttribute('fill', 'var(--dim)');
  marker.appendChild(mp); defs.appendChild(marker); svg.appendChild(defs);
  EDGES.forEach(function (e) {
    var A = tileRect(e.from), B = tileRect(e.to);
    if (!A || !B) return;
    var x1 = A.x + A.w, y1 = A.y + A.h / 2;
    var x2 = B.x, y2 = B.y + B.h / 2;
    var mx = Math.max(24, (x2 - x1) / 2);
    var p = document.createElementNS(SVGNS, 'path');
    p.setAttribute('d', 'M' + x1 + ',' + y1 + ' C' + (x1 + mx) + ',' + y1 + ' ' +
      (x2 - mx) + ',' + y2 + ' ' + x2 + ',' + y2);
    p.setAttribute('marker-end', 'url(#ah)');
    if (e.kind === 'cross') p.setAttribute('class', 'cross');
    p.setAttribute('data-from', e.from);
    p.setAttribute('data-to', e.to);
    svg.appendChild(p);
  });
}

// ---------- viewport: ONE camera over the one plane.
// A camera is {s, tx, ty} with screen = world * s + t, applied as a single
// transform on the world layer that holds BOTH the tile stage and the
// arrow SVG, so the two can never drift out of register. Until the
// viewport initializes (or if the script fails), the plane renders as
// the plain static grid — the viewport is an enhancement layer, added
// under .vp-live only once its handlers are live.
var VPMIN = 0.1, VPMAX = 2.5;
var vp = null;   // {el, world, svg, cam, fitted}
function clampCam(cam) {
  var vw = vp.el.clientWidth, vh = vp.el.clientHeight;
  cam.s = Math.min(VPMAX, Math.max(VPMIN, cam.s));
  var sw = WORLD.w * cam.s, sh = WORLD.h * cam.s;
  // Never let the plane be lost: at least 100px of it stays reachable.
  cam.tx = Math.min(vw - 100, Math.max(100 - sw, cam.tx));
  cam.ty = Math.min(vh - 100, Math.max(100 - sh, cam.ty));
  return cam;
}
function applyCam(animate) {
  if (!vp) return;
  clampCam(vp.cam);
  vp.world.classList.toggle('anim', !!animate);
  vp.world.style.transform =
    'translate(' + vp.cam.tx + 'px,' + vp.cam.ty + 'px) scale(' + vp.cam.s + ')';
  // Constant screen-space stroke: paths live in world coordinates, so
  // divide the stroke by the zoom (arrowheads, sized in stroke-width
  // units, follow automatically).
  vp.svg.style.setProperty('--sw', (1.6 / vp.cam.s).toFixed(3));
  vp.svg.style.setProperty('--swh', (2.6 / vp.cam.s).toFixed(3));
}
function fitCam(animate) {
  if (!vp || !vp.el.clientWidth) return;
  var s = Math.min((vp.el.clientWidth - 16) / WORLD.w,
                   (vp.el.clientHeight - 16) / WORLD.h);
  vp.cam = { s: s,
             tx: (vp.el.clientWidth - WORLD.w * s) / 2,
             ty: (vp.el.clientHeight - WORLD.h * s) / 2 };
  vp.fitted = true;
  applyCam(animate);
}
function ensureFit() {
  if (vp && !vp.fitted && vp.el.clientWidth) fitCam(false);
}
function centerOn(wx, wy, s, animate) {
  if (!vp) return;
  ensureFit();
  var ns = s || vp.cam.s;
  vp.cam = { s: ns,
             tx: vp.el.clientWidth / 2 - wx * ns,
             ty: vp.el.clientHeight / 2 - wy * ns };
  vp.fitted = true;
  applyCam(animate);
}
// Move the camera so the given tile is centered in the viewport — on
// BOTH axes, and without the CSS transition: a selection jump lands in
// its exact centered state immediately, never caught mid-flight.
function focusTile(id) {
  var r = tileRect(id);
  if (!vp || !r) return;
  ensureFit();
  var s = vp.cam.s;
  if (s < 0.5) s = 0.6;   // jumping from far out lands somewhere readable
  var ns = s;
  vp.cam = { s: ns,
             tx: vp.el.clientWidth / 2 - (r.x + r.w / 2) * ns,
             ty: vp.el.clientHeight / 2 - (r.y + r.h / 2) * ns };
  vp.fitted = true;
  applyCam(false);
}
// The plane's first tile: the unique depth-0 foundation anchor.
var FIRST_TILE = null;
for (var fk in LAYOUT) { if (LAYOUT[fk].depth === 0) FIRST_TILE = fk; }
function zoomAt(px, py, factor, animate) {
  if (!vp) return;
  ensureFit();
  var cam = vp.cam;
  var ns = Math.min(VPMAX, Math.max(VPMIN, cam.s * factor));
  var wx = (px - cam.tx) / cam.s, wy = (py - cam.ty) / cam.s;
  vp.cam = { s: ns, tx: px - wx * ns, ty: py - wy * ns };
  vp.fitted = true;
  applyCam(animate);
}
function buildViewport() {
  if (vp) return;   // idempotent: the init safety nets may call again
  var section = document.getElementById('plane');
  var el = document.querySelector('[data-viewport="plane"]');
  var world = document.querySelector('[data-world="plane"]');
  var svg = document.querySelector('[data-arrows="plane"]');
  if (!section || !el || !world || !svg) return;
  vp = { el: el, world: world, svg: svg,
         cam: { s: 1, tx: 0, ty: 0 }, fitted: false };
  section.classList.add('vp-live');
  // --- buttons
  $all('[data-vp]', section).forEach(function (b) {
    b.addEventListener('click', function () {
      var vw = el.clientWidth, vh = el.clientHeight;
      var act = b.getAttribute('data-vp');
      if (act === 'zin') zoomAt(vw / 2, vh / 2, 1.3, true);
      else if (act === 'zout') zoomAt(vw / 2, vh / 2, 1 / 1.3, true);
      else if (act === 'fit') {
        fitCam(true);
        markNav(document.querySelector('[data-plan-fit]'));
      }
      else if (act === 'reset') {
        // 1:1 semantics, exact: full size, centered on the first tile.
        // The highlight follows the subject: the first tile's era.
        var fr = FIRST_TILE ? tileRect(FIRST_TILE) : null;
        if (fr) {
          centerOn(fr.x + fr.w / 2, fr.y + fr.h / 2, 1, true);
          markEra(LAYOUT[FIRST_TILE].era);
        } else {
          centerOn(WORLD.w / 2, WORLD.h / 2, 1, true);
          markNav(null);
        }
      }
    });
  });
  // --- wheel: zoom toward the cursor
  el.addEventListener('wheel', function (e) {
    e.preventDefault();
    var rect = el.getBoundingClientRect();
    var d = e.deltaY * (e.deltaMode === 1 ? 33 : 1);
    zoomAt(e.clientX - rect.left, e.clientY - rect.top,
           Math.pow(1.0016, -d), false);
  }, { passive: false });
  // --- drag to pan, pinch to zoom (pointer events unify mouse + touch)
  var pointers = new Map();
  var lastPinch = 0, moved = 0, suppressClickUntil = 0;
  el.addEventListener('pointerdown', function (e) {
    if (e.target.closest('.vcontrols')) return;
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    moved = 0;
    // No setPointerCapture: move/up are tracked on window instead, so a
    // plain click on a tile keeps its normal target and handlers.
    if (pointers.size === 2) {
      var pts = Array.from(pointers.values());
      lastPinch = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
    }
  });
  window.addEventListener('pointermove', function (e) {
    if (!pointers.has(e.pointerId)) return;
    var prev = pointers.get(e.pointerId);
    var dx = e.clientX - prev.x, dy = e.clientY - prev.y;
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    ensureFit();
    if (pointers.size === 1) {
      moved += Math.abs(dx) + Math.abs(dy);
      if (moved > 2) {
        el.classList.add('grabbing');
        vp.cam.tx += dx; vp.cam.ty += dy;
        vp.fitted = true;
        applyCam(false);
      }
    } else if (pointers.size === 2) {
      var pts = Array.from(pointers.values());
      var dist = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
      var rect = el.getBoundingClientRect();
      var mxp = (pts[0].x + pts[1].x) / 2 - rect.left;
      var myp = (pts[0].y + pts[1].y) / 2 - rect.top;
      if (lastPinch > 0 && dist > 0) {
        vp.cam.tx += dx / 2; vp.cam.ty += dy / 2;
        applyCam(false);
        zoomAt(mxp, myp, dist / lastPinch, false);
      }
      lastPinch = dist;
      moved = 99;
    }
  });
  function endPointer(e) {
    if (pointers.delete(e.pointerId) && moved > 6) {
      suppressClickUntil = Date.now() + 350;
    }
    if (!pointers.size) el.classList.remove('grabbing');
  }
  window.addEventListener('pointerup', endPointer);
  window.addEventListener('pointercancel', endPointer);
  // A real drag must not also select the tile it started on.
  el.addEventListener('click', function (e) {
    if (Date.now() < suppressClickUntil) {
      e.stopPropagation();
      e.preventDefault();
    }
  }, true);
  // --- keyboard: arrows pan, +/− zoom, 0 resets (labelled in the hint)
  el.addEventListener('keydown', function (e) {
    if (e.target.closest('button, a, input, textarea, select')) return;
    var vw = el.clientWidth, vh = el.clientHeight, handled = true;
    ensureFit();
    switch (e.key) {
      case 'ArrowLeft': vp.cam.tx += 90; break;
      case 'ArrowRight': vp.cam.tx -= 90; break;
      case 'ArrowUp': vp.cam.ty += 90; break;
      case 'ArrowDown': vp.cam.ty -= 90; break;
      case '+': case '=': zoomAt(vw / 2, vh / 2, 1.25, true); return;
      case '-': case '_': zoomAt(vw / 2, vh / 2, 1 / 1.25, true); return;
      case '0': fitCam(true); markNav(document.querySelector('[data-plan-fit]')); return;
      default: handled = false;
    }
    if (handled) {
      e.preventDefault();
      vp.fitted = true;
      applyCam(false);
    }
  });
}
var resizeTimer = null;
window.addEventListener('resize', function () {
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(function () {
    if (vp && vp.el.clientWidth) applyCam(false);
  }, 150);
});

// ---------- selection + detail drawer
var selected = null;
var claimsByNode = {};
function el(tag, cls, text) {
  var e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}
function nameLink(id) {
  var a = el('a', null, DATA[id].name);
  a.href = '#node-' + id;
  a.addEventListener('click', function (ev) { ev.preventDefault(); selectNode(id, true); });
  return a;
}
function claimForm(nodeId) {
  var form = el('form', 'claimform');
  form.hidden = true;
  form.setAttribute('data-form-for', nodeId);
  var l1 = el('label', null, 'Your name or handle');
  var i1 = el('input'); i1.name = 'claimant'; i1.maxLength = 64; i1.required = true;
  i1.setAttribute('autocomplete', 'off');
  l1.appendChild(i1);
  var l2 = el('label', null, 'Evidence link — a URL to a verifiable result claiming this step is complete');
  var i2 = el('input'); i2.name = 'evidence'; i2.type = 'url'; i2.required = true;
  i2.placeholder = 'https://…'; i2.setAttribute('autocomplete', 'off');
  l2.appendChild(i2);
  var btn = el('button', 'claimbtn', 'Submit claim'); btn.type = 'submit';
  var msg = el('span', 'claimmsg'); msg.setAttribute('role', 'status');
  form.appendChild(l1); form.appendChild(l2); form.appendChild(btn); form.appendChild(msg);
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    msg.textContent = 'Submitting…';
    fetch('/tech-tree/api/claim', {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ node: nodeId, claimant: i1.value.trim(), evidence: i2.value.trim() })
    }).then(function (r) {
      return r.json().then(function (d) { return { ok: r.ok, data: d }; });
    }).then(function (res) {
      if (!res.ok) throw new Error(res.data.error || 'submission rejected');
      msg.textContent = 'Claim recorded — thank you. It is shown as a claim, with its evidence.';
      form.reset(); form.hidden = true;
      loadClaims();
    }).catch(function (err) {
      msg.textContent = 'Could not record the claim: ' + err.message;
    });
  });
  return form;
}
function claimsBox(nodeId) {
  var box = el('div', 'claims');
  box.setAttribute('data-claims-for', nodeId);
  fillClaims(box, nodeId);
  return box;
}
function fillClaims(box, nodeId) {
  box.textContent = '';
  var list = claimsByNode[nodeId] || [];
  if (!list.length) return;
  box.appendChild(el('span', 'badge', 'Claimed complete — evidence submitted'));
  list.forEach(function (c) {
    var div = el('div', 'claim');
    div.appendChild(el('span', 'who', c.claimant));
    div.appendChild(document.createTextNode(' — '));
    var a = el('a', null, 'evidence');
    a.href = c.evidence; a.rel = 'noopener noreferrer';
    div.appendChild(a);
    div.appendChild(el('span', 'when', ' · ' + String(c.ts || '').slice(0, 10)));
    box.appendChild(div);
  });
}
function claimToggle(nodeId) {
  var b = el('button', 'claimbtn', 'Mark complete — with evidence');
  b.type = 'button';
  b.addEventListener('click', function () {
    var f = document.querySelector('[data-form-for="' + nodeId + '"]');
    if (f) f.hidden = !f.hidden;
  });
  return b;
}
function nodeBlock(id, headingTag) {
  var n = DATA[id];
  var wrap = el('div');
  var head = el('div', 'tilehead');
  head.appendChild(el(headingTag || 'h3', null, n.name));
  head.appendChild(el('span', 'window', win(n)));
  wrap.appendChild(head);
  wrap.appendChild(el('p', 'coord', n.coord + ' · ' + id));
  var chips = el('p', 'chips');
  chips.appendChild(el('span', 'chip', n.grounding));
  chips.appendChild(el('span', 'chip ' + (n.spine ? 'spine' : 'branch'), n.spine ? 'spine' : 'branch'));
  if (n.power_w) chips.appendChild(el('span', 'chip power', String(n.power_w) + ' W · ' + (n.curve || '') + ' curve'));
  wrap.appendChild(chips);
  wrap.appendChild(el('p', 'unlocks', n.unlocks));
  var crit = el('p', 'criterion');
  var strong = el('strong', null, 'Done when: ');
  crit.appendChild(strong);
  crit.appendChild(document.createTextNode(n.criterion));
  wrap.appendChild(crit);
  if (n.progress) {
    var pr = el('div', 'progress');
    pr.appendChild(el('div', null, 'Build progress — ' + n.progress.pct + '% (' + n.progress.basis + ')'));
    var bar = el('div', 'bar');
    var fill = el('div', 'fill');
    fill.style.width = n.progress.pct + '%';
    bar.appendChild(fill); pr.appendChild(bar);
    pr.appendChild(el('p', 'note', n.progress.measure));
    pr.appendChild(el('p', 'note', 'Source: ' + n.progress.source));
    wrap.appendChild(pr);
  }
  if (n.links && n.links.length) {
    var lp = el('p', 'links', 'In the world: ');
    n.links.forEach(function (l, i) {
      if (i) lp.appendChild(document.createTextNode(' · '));
      var a = el('a', null, l.label);
      a.href = l.url; a.rel = 'noopener noreferrer';
      lp.appendChild(a);
    });
    wrap.appendChild(lp);
  }
  var deps = el('p', 'deps');
  if (n.prereqs.length) {
    deps.appendChild(document.createTextNode('Depends on: '));
    n.prereqs.forEach(function (p, i) {
      if (i) deps.appendChild(document.createTextNode(' · '));
      deps.appendChild(nameLink(p));
    });
  } else {
    deps.appendChild(document.createTextNode('Foundation step — no prerequisites.'));
  }
  wrap.appendChild(deps);
  if (n.dependents.length) {
    var req = el('p', 'deps');
    req.appendChild(document.createTextNode('Required by: '));
    n.dependents.forEach(function (d, i) {
      if (i) req.appendChild(document.createTextNode(' · '));
      req.appendChild(nameLink(d));
    });
    wrap.appendChild(req);
  }
  var sb = el('button', 'claimbtn ghost', 'Read in the scroll ↓');
  sb.type = 'button';
  sb.addEventListener('click', function () { scrollToLine(id); });
  wrap.appendChild(sb);
  wrap.appendChild(claimsBox(id));
  wrap.appendChild(claimToggle(id));
  wrap.appendChild(claimForm(id));
  return wrap;
}
// ---------- the other view: jump to a step's entry in the 1D scroll
function scrollToLine(id) {
  var entry = document.getElementById('line-' + id);
  if (!entry) return;
  if (entry.style.display === 'none') clearSearch();
  entry.scrollIntoView({ behavior: 'smooth', block: 'center' });
  entry.classList.remove('flashline');
  void entry.offsetWidth;
  entry.classList.add('flashline');
  setTimeout(function () { entry.classList.remove('flashline'); }, 2600);
  try { history.replaceState(null, '', '#line-' + id); } catch (e) {}
}
function selectNode(id, scroll) {
  selected = id;
  $all('.tile').forEach(function (t) {
    t.classList.toggle('sel', t.getAttribute('data-node') === id);
  });
  $all('svg.arrows path').forEach(function (p) {
    p.classList.toggle('hot',
      p.getAttribute('data-from') === id || p.getAttribute('data-to') === id);
  });
  var n = DATA[id];
  if (!n) return;
  if (n.part_of) { selectNode(n.part_of, scroll); return; }
  var drawer = document.getElementById('drawer');
  drawer.textContent = '';
  var close = el('button', 'claimbtn ghost', 'Close ✕');
  close.type = 'button';
  close.style.cssFloat = 'right';
  close.addEventListener('click', function () { drawer.hidden = true; });
  drawer.appendChild(close);
  drawer.appendChild(el('div', 'eyebrow', 'ERA ' + ROMAN[n.era] + ' — STEP DETAIL'));
  drawer.appendChild(nodeBlock(id, 'h2'));
  if (n.subs.length) {
    drawer.appendChild(el('h3', null, 'Decomposition — ' + n.subs.length + ' steps beneath this one'));
    n.subs.forEach(function (sid) {
      var row = el('div', 'subrow');
      row.setAttribute('id', 'sub-' + sid);
      row.appendChild(nodeBlock(sid, 'h4'));
      drawer.appendChild(row);
    });
  }
  drawer.hidden = false;
  try { history.replaceState(null, '', '#node-' + id); } catch (e) {}
  if (scroll) {
    // Drive the camera so the selected tile is centered in the
    // viewport — selecting something off-screen without moving the
    // camera would strand the selection outside the visible plane.
    focusTile(id);
    markEra(n.era);   // the highlight follows the camera's subject
    drawer.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}
$all('.tile').forEach(function (t) {
  var id = t.getAttribute('data-node');
  t.addEventListener('click', function () { selectNode(id, false); });
  t.addEventListener('keydown', function (ev) {
    if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); selectNode(id, false); }
  });
  var sb = t.querySelector('[data-scrolljump]');
  if (sb) sb.addEventListener('click', function (ev) {
    ev.stopPropagation();
    scrollToLine(id);
  });
});
$all('[data-jump]').forEach(function (a) {
  a.addEventListener('click', function (ev) {
    ev.preventDefault();
    selectNode(a.getAttribute('data-jump'), true);
  });
});
$all('[data-showtree]').forEach(function (b) {
  b.addEventListener('click', function () {
    selectNode(b.getAttribute('data-showtree'), true);
  });
});
$all('[data-linejump]').forEach(function (a) {
  a.addEventListener('click', function (ev) {
    ev.preventDefault();
    scrollToLine(a.getAttribute('data-linejump'));
  });
});

// ---------- one search across both views (tiles highlight, scroll filters)
var HAY = {};
for (var hk in DATA) {
  var hn = DATA[hk];
  HAY[hk] = (hn.name + ' ' + hn.coord + ' ' + hk + ' ' +
    (hn.unlocks || '') + ' ' + hn.criterion).toLowerCase();
}
function applySearch() {
  var input = document.getElementById('search-input');
  var q = input.value.trim().toLowerCase();
  var msg = document.getElementById('search-msg');
  var lineCount = 0;
  $all('.tile').forEach(function (t) {
    var m = !q || HAY[t.getAttribute('data-node')].indexOf(q) !== -1;
    t.classList.toggle('dimmed', !!q && !m);
    t.classList.toggle('hit', !!q && m);
  });
  $all('.oneline').forEach(function (e) {
    var m = !q || HAY[e.getAttribute('data-line')].indexOf(q) !== -1;
    e.style.display = m ? '' : 'none';
    e.classList.toggle('hit', !!q && m);
    if (m && q) lineCount++;
  });
  msg.textContent = q
    ? lineCount + ' of 232 steps match — highlighted in the tree, filtered in the scroll.'
    : '';
}
function clearSearch() {
  document.getElementById('search-input').value = '';
  applySearch();
}
document.getElementById('search-input').addEventListener('input', applySearch);
document.getElementById('search-clear').addEventListener('click', clearSearch);

// ---------- claims (dynamic; rendered with textContent only)
function renderClaims(claims) {
  claimsByNode = {};
  claims.forEach(function (c) { (claimsByNode[c.node] = claimsByNode[c.node] || []).push(c); });
  $all('.tile').forEach(function (t) {
    var id = t.getAttribute('data-node');
    var has = !!claimsByNode[id];
    t.classList.toggle('claimed', has);
    var dot = t.querySelector('[data-claimdot]');
    if (dot) dot.hidden = !has;
  });
  $all('[data-claims-for]').forEach(function (box) {
    fillClaims(box, box.getAttribute('data-claims-for'));
  });
  document.getElementById('claimed-count').textContent = String(Object.keys(claimsByNode).length);
}
function loadClaims() {
  fetch('/tech-tree/api/claims').then(function (r) {
    if (!r.ok) throw new Error('claims service returned ' + r.status);
    return r.json();
  }).then(function (data) {
    renderClaims(data.claims || []);
  }).catch(function () {
    document.getElementById('claimed-count').textContent = '0';
    document.getElementById('claims-state').textContent =
      ' The claims service is not reachable from here right now; claims already submitted are stored and will render when it is.';
  });
}
loadClaims();

// ---------- coordinate / id jump
function doJump() {
  var raw = document.getElementById('jump-input').value.trim();
  var msg = document.getElementById('jump-msg');
  var id = null;
  if (DATA[raw]) id = raw;
  else {
    for (var k in DATA) { if (DATA[k].coord === raw) { id = k; break; } }
  }
  if (id) {
    var anchor = DATA[id].part_of || id;
    selectNode(anchor, true);
    msg.textContent = 'At ' + DATA[id].coord + ' — ' + DATA[id].name + '.';
  } else {
    msg.textContent = 'No step at that coordinate.';
  }
}
document.getElementById('jump-btn').addEventListener('click', doJump);
document.getElementById('jump-input').addEventListener('keydown', function (ev) {
  if (ev.key === 'Enter') doJump();
});

// ---------- init, non-racy on first load: this script sits at the
// end of the body and normally runs while the document is still
// parsing, so initialization proper waits for DOMContentLoaded (or
// runs at once if parsing already finished); a window-load safety
// net retries if anything still left the plane uninitialized, and
// buildViewport is idempotent, so a second call is harmless.
function initPlane() {
  try { buildViewport(); } catch (err) {
    if (window.console) console.warn('viewport init failed', err);
  }
  drawArrows();
  fitCam(false);
  if (location.hash && location.hash.indexOf('#node-') === 0) {
    var hid = location.hash.slice(6);
    if (DATA[hid]) selectNode(DATA[hid].part_of || hid, true);
  }
  if (location.hash && location.hash.indexOf('#line-') === 0) {
    var lid = location.hash.slice(6);
    if (DATA[lid]) scrollToLine(lid);
  }
}
if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initPlane);
} else {
  initPlane();
}
window.addEventListener('load', function () {
  if (!vp) initPlane();
  else if (!vp.fitted) fitCam(false);
});
"""


if __name__ == "__main__":
    main()
