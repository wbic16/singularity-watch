#!/usr/bin/env python3
"""Build the Civ III F6 rendering of the frozen Kardashev 2.0 Tech Tree.

Reads the FROZEN tree.json (sha256 b8406ab2…, asserted) and layout.json
(from layout_civ.py — tile placement as data alongside the graph, the
graph itself untouched) and writes page-civ/index.html:

- one panel per era, like the Civ III science advisor's era screens;
- the 50 anchors as TILES, placed left->right by dependency depth,
  row-ordered by barycenter against their prerequisite neighbours so
  related technologies sit adjacent;
- prerequisite arrows drawn tile->tile inside each panel (SVG, drawn
  by JS from the live DOM so they track the real tile positions);
- cross-era prerequisites as edge markers on the tiles (Civ III shows
  them at panel edges): an outbound chip on the source tile, an
  inbound chip on the target, each jumping to the other panel;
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
"""
import hashlib
import html
import json
import time
from pathlib import Path

import build_page  # theme_blocks + fmt_w (its main() is __main__-guarded)
import layout_civ

HERE = Path(__file__).resolve().parent
OUT = HERE / "page-civ" / "index.html"
FROZEN_SHA = layout_civ.FROZEN_SHA
# Successor to the freeze: identical graph, power_model seed changed
# 4 kW -> 2 kW by Will Prime's directed decision (2026-11-29 01:04 CST,
# "Pick 2 kilowatts as the 2027 baseline."), applied by apply_seed.py.
# Predecessor: FROZEN_SHA. See SHIP-RECORD.md.
TREE_SHA = "d6553d63eaa72303b912400a442c781cbab416b7b6e9275bba69682af60f19c2"
ROMAN = {"era-1": "I", "era-2": "II", "era-3": "III", "era-4": "IV", "era-5": "V"}


def ee_now():
    return (int(time.time()) - 1795327200) // 420 + 1


def window_s(n):
    return f"{n['start']}" if n["start"] == n["end"] else f"{n['start']}–{n['end']}"


def main():
    raw = (HERE / "tree.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == TREE_SHA, "tree.json not the successor"
    tree = json.loads(raw)
    layout = json.loads((HERE / "layout.json").read_text())
    # layout was computed over the frozen graph; the successor's graph
    # is byte-identical (only power_model changed), so it still holds.
    assert layout["source_tree_sha256"] == FROZEN_SHA
    nodes = tree["nodes"]
    by_id = {n["id"]: n for n in nodes}
    dependents = {n["id"]: [] for n in nodes}
    for n in nodes:
        for p in n["prereqs"]:
            dependents[p].append(n["id"])
    tiles = layout["tiles"]
    cross_out, cross_in = {}, {}
    for e in layout["edges_cross"]:
        cross_out.setdefault(e["from"], []).append(e)
        cross_in.setdefault(e["to"], []).append(e)

    def esc(s):
        return html.escape(str(s))

    def chips_for(n):
        chips = [f'<span class="chip ground-{n["grounding"]}">{n["grounding"]}</span>',
                 f'<span class="chip {"spine" if n["spine"] else "branch"}">'
                 f'{"spine" if n["spine"] else "branch"}</span>']
        if n.get("power_w"):
            chips.append(f'<span class="chip power">{build_page.fmt_w(n["power_w"])}</span>')
        if n.get("progress"):
            chips.append(f'<span class="chip prog">{n["progress"]["pct"]}% built</span>')
        return " ".join(chips)

    def cross_chips(nid):
        out = []
        for e in cross_out.get(nid, []):
            t = by_id[e["to"]]
            out.append(f'<button type="button" class="xchip out" data-xjump="{e["to"]}" '
                       f'title="Unlocks, in {ROMAN[e["to_era"]]}: {esc(t["name"])}">'
                       f'→ Era {ROMAN[e["to_era"]]}: {esc(t["name"])}</button>')
        for e in cross_in.get(nid, []):
            s = by_id[e["from"]]
            out.append(f'<button type="button" class="xchip in" data-xjump="{e["from"]}" '
                       f'title="Requires, from {ROMAN[e["from_era"]]}: {esc(s["name"])}">'
                       f'← Era {ROMAN[e["from_era"]]}: {esc(s["name"])}</button>')
        return f'<div class="xchips">{"".join(out)}</div>' if out else ""

    def tile(n):
        t = tiles[n["id"]]
        subs = [s for s in nodes if s.get("part_of") == n["id"]]
        subnote = f'<div class="subnote">{len(subs)} steps beneath ▸</div>' if subs else ""
        return f"""<article class="tile" id="node-{n['id']}" data-node="{n['id']}"
  style="grid-column:{t['col']};grid-row:{t['row']}" tabindex="0" role="button"
  aria-label="{esc(n['name'])}">
  <div class="tilehead"><h3>{esc(n['name'])}</h3><span class="window">{window_s(n)}</span></div>
  <p class="unlocks">{esc(n['unlocks'])}</p>
  <p class="chips">{chips_for(n)}</p>{subnote}{cross_chips(n['id'])}
  <button type="button" class="scrollbtn" data-scrolljump="{n['id']}"
    title="Jump to this step's entry in the 1D scroll below">Read in the scroll ↓</button>
  <span class="claimdot" data-claimdot="{n['id']}" hidden>● claimed</span>
</article>"""

    panels = []
    for era in tree["eras"]:
        mem = [n for n in nodes if n["era"] == era["id"] and not n.get("part_of")]
        mem.sort(key=lambda n: (tiles[n["id"]]["col"], tiles[n["id"]]["row"]))
        ncol = max(tiles[n["id"]]["col"] for n in mem)
        panels.append(f"""<section class="erapanel" id="panel-{era['id']}" data-era="{era['id']}">
<div class="sechead"><div class="eyebrow">{esc(era['window'])}</div>
<h2>{esc(era['name'])}</h2></div>
<p class="note">{esc(era['blurb'])}</p>
<div class="stagewrap"><div class="stage" data-stage="{era['id']}"
  style="grid-template-columns:repeat({ncol},248px)">
<svg class="arrows" data-arrows="{era['id']}" aria-hidden="true"></svg>
{''.join(tile(n) for n in mem)}
</div></div>
</section>""")

    tabs = "".join(
        f'<button type="button" class="eratab" data-era-tab="{e["id"]}">'
        f'Era {ROMAN[e["id"]]} · {esc(e["window"])}</button>' for e in tree["eras"])
    tabs += '<button type="button" class="eratab" data-era-tab="all">All eras</button>'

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
<p class="note">The whole tree flattened to a single reading — every one of the 232 steps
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
    ee = ee_now()
    page = TEMPLATE.replace("__THEMES__", build_page.theme_blocks())
    page = page.replace("__SUBTITLE__", esc(tree["subtitle"]))
    page = page.replace("__TABS__", tabs)
    page = page.replace("__PANELS__", "".join(panels))
    page = page.replace("__ENDPOINT__", endpoint_html)
    page = page.replace("__SPINE__", spine_html)
    page = page.replace("__ONED__", oned_html)
    page = page.replace("__DATA_JSON__", json.dumps(data))
    page = page.replace("__EDGES_JSON__", json.dumps(layout["edges_in"]))
    page = page.replace("__PAGE_JS__", PAGE_JS)
    page = page.replace("__EE__", str(ee))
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
<meta name="description" content="The backstory of The Exocortex of 2130 as a Civ III-style tech tree: 232 steps in five eras, tiles laid out by dependency, prerequisite arrows, and community completion claims submitted with evidence.">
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
.stagewrap { overflow-x:auto; padding:6px 2px 14px; }
.stage { display:grid; gap:34px 64px; position:relative; width:max-content; padding:10px; }
svg.arrows { position:absolute; inset:0; pointer-events:none; overflow:visible; }
svg.arrows path { fill:none; stroke:var(--dim); stroke-width:1.6; opacity:.55; }
svg.arrows path.hot { stroke:var(--accent); stroke-width:2.6; opacity:1; }
svg.arrows marker path { fill:var(--dim); stroke:none; }
.tile { border:1px solid var(--line); background:var(--panel); border-radius:10px;
  padding:12px 14px; width:248px; cursor:pointer; position:relative; z-index:1; }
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
.xchips { display:flex; flex-direction:column; gap:4px; margin-top:.45em; }
.xchip { background:var(--input); color:var(--fg); border:1px dashed var(--accent);
  border-radius:8px; padding:3px 8px; cursor:pointer; font:inherit; font-size:.8em; text-align:left; }
.xchip:hover { border-style:solid; }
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
  <p class="sub">Laid out like a science advisor screen: one panel per era, technologies as
  tiles flowing left → right by dependency depth, prerequisite arrows drawn tile → tile.
  Prerequisites that cross an era boundary ride the tile edge as markers — follow one and
  the tree turns the page for you. Select any tile for its full record: criterion,
  coordinate, what it unlocks, and the steps beneath it. The same tree is printed in full
  below as one scroll — every step with its criterion — and the two views are one
  instrument: tiles and detail panels jump down to their scroll entries, scroll entries
  jump back up to their tiles, and the search box filters both views at once.</p>
  <p class="sub"><a href="/">← Singularity Watch</a> · <a href="/kardashev.html">Climb the Kardashev Ladder</a></p>
  <div class="cta"><strong>Claimed:</strong> <span id="claimed-count">…</span> of 232 steps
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

<footer>The Kardashev 2.0 Tech Tree — Singularity Watch. Tiles are the tree's 50 anchor
steps; each anchor's decomposition (182 further steps, 232 in all) opens in its detail
panel and is printed, indented under its reading position, in the one-scroll projection
below the tree. The two views are cross-linked: every tile reaches its scroll entry,
every scroll entry reaches its tile, and one search covers both. Completion claims are submitted by visitors with evidence links and are stored as
claims, not verdicts. The tree's data, validator, layout data, and worked logic live in the
singularity-watch repository (tech-tree/).
<span class="stamp">Civ III layout · EE __EE__</span> · <a href="/">Back to Singularity Watch</a>.</footer>

<script>
"use strict";
var DATA = __DATA_JSON__;
var EDGES_IN = __EDGES_JSON__;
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
function win(n) { return n.start === n.end ? String(n.start) : n.start + '–' + n.end; }

// ---------- era panels (Civ III advisor: one era screen at a time, or all)
var currentEra = 'era-1';
function activateEra(era) {
  currentEra = era;
  $all('.eratab').forEach(function (b) {
    b.classList.toggle('on', b.getAttribute('data-era-tab') === era);
  });
  $all('.erapanel').forEach(function (p) {
    p.style.display = (era === 'all' || p.getAttribute('data-era') === era) ? '' : 'none';
  });
  requestAnimationFrame(drawAllArrows);
}
$all('.eratab').forEach(function (b) {
  b.addEventListener('click', function () { activateEra(b.getAttribute('data-era-tab')); });
});

// ---------- prerequisite arrows inside each era panel (SVG over the tile grid)
var SVGNS = 'http://www.w3.org/2000/svg';
function drawArrows(era) {
  var stage = document.querySelector('[data-stage="' + era + '"]');
  var svg = document.querySelector('[data-arrows="' + era + '"]');
  if (!stage || !svg || stage.offsetParent === null) return;
  while (svg.firstChild) svg.removeChild(svg.firstChild);
  var sr = stage.getBoundingClientRect();
  svg.setAttribute('width', stage.scrollWidth);
  svg.setAttribute('height', stage.scrollHeight);
  svg.setAttribute('viewBox', '0 0 ' + stage.scrollWidth + ' ' + stage.scrollHeight);
  var defs = document.createElementNS(SVGNS, 'defs');
  var marker = document.createElementNS(SVGNS, 'marker');
  marker.setAttribute('id', 'ah-' + era);
  marker.setAttribute('viewBox', '0 0 10 10');
  marker.setAttribute('refX', '9'); marker.setAttribute('refY', '5');
  marker.setAttribute('markerWidth', '7'); marker.setAttribute('markerHeight', '7');
  marker.setAttribute('orient', 'auto-start-reverse');
  var mp = document.createElementNS(SVGNS, 'path');
  mp.setAttribute('d', 'M0,0 L10,5 L0,10 z');
  mp.setAttribute('fill', 'var(--dim)');
  marker.appendChild(mp); defs.appendChild(marker); svg.appendChild(defs);
  EDGES_IN.forEach(function (e) {
    var a = document.getElementById('node-' + e.from);
    var b = document.getElementById('node-' + e.to);
    if (!a || !b) return;
    if (DATA[e.from].era !== era) return;
    var ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
    var x1 = ra.right - sr.left, y1 = ra.top - sr.top + ra.height / 2;
    var x2 = rb.left - sr.left, y2 = rb.top - sr.top + rb.height / 2;
    var mx = Math.max(24, (x2 - x1) / 2);
    var p = document.createElementNS(SVGNS, 'path');
    p.setAttribute('d', 'M' + x1 + ',' + y1 + ' C' + (x1 + mx) + ',' + y1 + ' ' +
      (x2 - mx) + ',' + y2 + ' ' + x2 + ',' + y2);
    p.setAttribute('marker-end', 'url(#ah-' + era + ')');
    p.setAttribute('data-from', e.from);
    p.setAttribute('data-to', e.to);
    svg.appendChild(p);
  });
}
function drawAllArrows() {
  ['era-1', 'era-2', 'era-3', 'era-4', 'era-5'].forEach(drawArrows);
}
var resizeTimer = null;
window.addEventListener('resize', function () {
  clearTimeout(resizeTimer);
  resizeTimer = setTimeout(drawAllArrows, 150);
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
  if (currentEra !== 'all' && currentEra !== n.era) activateEra(n.era);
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
    var tile = document.getElementById('node-' + id);
    if (tile) tile.scrollIntoView({ behavior: 'smooth', block: 'center' });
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
$all('[data-xjump]').forEach(function (b) {
  b.addEventListener('click', function (ev) {
    ev.stopPropagation();
    selectNode(b.getAttribute('data-xjump'), true);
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
  if (q && currentEra !== 'all') activateEra('all');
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

// ---------- init: era from hash or Era I; deep link selects the tile
activateEra('era-1');
if (location.hash && location.hash.indexOf('#node-') === 0) {
  var hid = location.hash.slice(6);
  if (DATA[hid]) selectNode(DATA[hid].part_of || hid, true);
}
if (location.hash && location.hash.indexOf('#line-') === 0) {
  var lid = location.hash.slice(6);
  if (DATA[lid]) scrollToLine(lid);
}
"""


if __name__ == "__main__":
    main()
