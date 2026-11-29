#!/usr/bin/env python3
"""Generate tech-tree/index.html from tree.json (task 32.5.10/7.5.10/6.5.9).

The page is the backstory of The Exocortex of 2130, presented as a 9D
phext-addressed space: every step carries its coordinate, and the
page's navigation is coordinate movement — axis filters, coordinate
jump, prerequisite chains as traversal, and a projection ladder
(9D -> grouped rungs -> 2D charts -> the 1D backstory scroll) in
which every projection is a view of the same addressed object.

Conventions follow singularitywatch.org: one self-contained HTML
file, the homepage's CSS custom-property theme system (dark default,
light via the shared 'sw-theme' localStorage key), the site fonts, no
external assets. Theme blocks are extracted from the freshly built
homepage dist so the page can never drift from the site's palette.

Claims are dynamic: the page fetches /tech-tree/api/claims and posts
to /tech-tree/api/claim (the claims service, proxied by nginx). Claim
data is rendered with textContent only — never innerHTML.
"""
import html
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIST_INDEX = HERE.parent / "singularity-watch-unlock" / "site" / "dist" / "index.html"
OUT = HERE / "page" / "index.html"

SUP = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def fmt_w(w):
    """Format watts as HTML: 4 kW, 1.5×10^11 W, 3.828×10^26 W."""
    if w < 1000:
        return f"{w:g} W"
    if w < 1e6:
        return f"{w / 1e3:g} kW"
    exp = int(math.floor(math.log10(w)))
    mant = w / 10 ** exp
    mant_s = f"{mant:.3g}"
    return f"{mant_s}×10{str(exp).translate(SUP)} W"


def fmt_w_plain(w):
    if w < 1000:
        return f"{w:g} W"
    if w < 1e6:
        return f"{w / 1e3:g} kW"
    exp = int(math.floor(math.log10(w)))
    return f"{w / 10 ** exp:.3g}e{exp} W"


def theme_blocks():
    src = DIST_INDEX.read_text()
    dark = re.search(r':root, :root\[data-theme="dark"\] \{.*?\n\s*\}', src, re.S).group(0)
    light = re.search(r':root\[data-theme="light"\] \{.*?\n\s*\}', src, re.S).group(0)
    return dark + "\n" + light


def window_s(n):
    return f"{n['start']}" if n["start"] == n["end"] else f"{n['start']}–{n['end']}"


def main():
    tree = json.loads((HERE / "tree.json").read_text())
    nodes = tree["nodes"]
    by_id = {n["id"]: n for n in nodes}
    dependents = {n["id"]: [] for n in nodes}
    for n in nodes:
        for p in n["prereqs"]:
            dependents[p].append(n["id"])
    themes = theme_blocks()
    total = len(nodes)

    def coord_link(nid):
        n = by_id[nid]
        return (f'<a href="#node-{nid}" data-jump="{nid}">'
                f'{html.escape(n["name"])}</a> '
                f'<span class="coordsm">{n["coord"]}</span>')

    def node_card(n, sub=False):
        cls = "node subnode" if sub else "node"
        chips = [f'<span class="chip ground-{n["grounding"]}">{n["grounding"]}</span>',
                 f'<span class="chip {"spine" if n["spine"] else "branch"}">'
                 f'{"spine" if n["spine"] else "branch"}</span>']
        if n.get("power_w"):
            chips.append(f'<span class="chip power">{fmt_w(n["power_w"])}'
                         f' · {n["curve"]} curve</span>')
        power = ""
        prog = ""
        if n.get("progress"):
            p = n["progress"]
            prog = f"""
  <div class="progress"><div class="progresshead"><span>Build progress — {p['pct']}%</span>
  <span class="basis">{p['basis']}</span></div>
  <div class="bar"><div class="fill" style="width:{p['pct']}%"></div></div>
  <p class="measure">{html.escape(p['measure'])}</p>
  <p class="measure dim">Source: {html.escape(p['source'])}</p></div>"""
        links = ""
        if n.get("links"):
            links = ('<p class="links">In the world: ' + " · ".join(
                f'<a href="{html.escape(l["url"])}" rel="noopener noreferrer">'
                f'{html.escape(l["label"])}</a>' for l in n["links"]) + "</p>")
        if n["prereqs"]:
            deps = "Depends on: " + " · ".join(coord_link(p) for p in n["prereqs"])
        else:
            deps = "Foundation step — no prerequisites."
        reqby = ""
        if dependents[n["id"]]:
            reqby = ('<p class="deps">Required by: ' +
                     " · ".join(coord_link(d) for d in dependents[n["id"]]) + "</p>")
        kids = ""
        if not sub:
            subs = [s for s in nodes if s.get("part_of") == n["id"]]
            if subs:
                kids = ('<div class="subs"><p class="subshead">Decomposition — '
                        f'{len(subs)} steps beneath this one</p>' +
                        "".join(node_card(s, sub=True) for s in subs) + "</div>")
        return f"""<article class="{cls}" id="node-{n['id']}" data-era="{n['era']}"
  data-shelf="{'spine' if n['spine'] else 'branch'}" data-domain="{n['domain']}"
  data-collection="{n['coord'].split('/')[1].split('.')[0]}">
  <div class="nodehead"><h3>{html.escape(n['name'])}</h3><span class="window">{window_s(n)}</span></div>
  <p class="coord">{n['coord']} <span class="dim">· {n['id']}</span></p>
  <p class="chips">{' '.join(chips)}</p>
  <p class="unlocks">{html.escape(n['unlocks'])}</p>
  <p class="criterion"><strong>Done when:</strong> {html.escape(n['criterion'])}</p>
  {prog}{links}
  <p class="deps">{deps}</p>{reqby}
  <div class="claims" data-claims-for="{n['id']}"></div>
  <button type="button" class="claimbtn" data-claim-toggle="{n['id']}">Mark complete — with evidence</button>
  <form class="claimform" data-claim-form="{n['id']}" hidden>
    <label>Your name or handle
      <input name="claimant" maxlength="64" required autocomplete="off"></label>
    <label>Evidence link — a URL to a verifiable result claiming this step is complete
      <input name="evidence" type="url" required placeholder="https://…" autocomplete="off"></label>
    <button type="submit" class="claimbtn">Submit claim</button>
    <span class="claimmsg" role="status"></span>
  </form>{kids}
</article>"""

    # ---- endpoint section
    ep = tree["endpoint"]
    ep_cards = "".join(
        f'<div class="epcard"><h3>{html.escape(c["title"])}</h3>'
        f'<p>{html.escape(c["text"])}</p></div>' for c in ep["components"])
    endpoint_html = f"""<section class="endpoint">
<div class="sechead"><div class="eyebrow">2130 — THE ENDPOINT</div>
<h2>{html.escape(ep['title'])}</h2></div>
<p class="note">{html.escape(ep['intro'])}</p>
<div class="epgrid">{ep_cards}</div>
</section>"""

    # ---- power spine section (numbers rendered from the model in tree.json)
    pm = tree["power_model"]
    ex = pm["exocortex"]
    civ = pm["civilization"]
    ck = " · ".join(f"{c['year']}: {html.escape(c['label'])}" for c in ex["checkpoints"])
    spine_html = f"""<section class="spinesection">
<div class="sechead"><div class="eyebrow">THE QUANTIFIED SPINE</div>
<h2>Three curves, printed with their arithmetic</h2></div>
<p><strong>Exocortex curve.</strong> Seed: {ex['seed_w']:,} W in {ex['seed_year']} —
{html.escape(ex['seed_basis'])}</p>
<p>Growth +0.137% per day (doubling every 506 days). Checkpoints a stranger can audit:
{ck}. Kardashev K = (log₁₀ P − 6) / 10.</p>
<p><strong>Civilization curve.</strong> {html.escape(civ['basis'])}
(Terawatt-scale terrestrial steps are checked against this curve, never against the
Exocortex curve — the two are not interchangeable.)</p>
<p><strong>Swarm schedule.</strong> {html.escape(pm['swarm']['basis'])}</p>
<p class="note">Every step that claims power carries its wattage and the curve it rides;
the tree's validator (rule R10) fails the build if a claim exceeds its curve at the
step's end year. Solar luminosity: 3.828×10²⁶ W; 1% = 3.828×10²⁴ W; 10% = 3.828×10²⁵ W.</p>
</section>"""

    # ---- era sections
    eras_html = []
    for era in tree["eras"]:
        cards = "".join(node_card(n) for n in nodes
                        if n["era"] == era["id"] and not n.get("part_of"))
        eras_html.append(f"""<div class="sechead"><div class="eyebrow">{html.escape(era['window'])}</div><h2>{html.escape(era['name'])}</h2></div>
<p class="note">{html.escape(era['blurb'])}</p>
{cards}""")

    # ---- 1D backstory (static, in reading order)
    entries = []
    for nid in tree["reading_order"]:
        n = by_id[nid]
        req = dependents[nid]
        req_s = (" — required by " + ", ".join(by_id[r]["name"] for r in req[:3])
                 + ("…" if len(req) > 3 else "")) if req else " — the endpoint itself" \
            if nid == "kardashev-2" else ""
        entries.append(
            f'<p class="oneline"><a href="#node-{nid}" data-jump="{nid}">'
            f'<span class="coordsm">{n["coord"]}</span> {html.escape(n["name"])}</a>'
            f'<span class="dim">{req_s}</span><br>'
            f'<span class="onecrit">Done when: {html.escape(n["criterion"])}</span></p>')
    oned_html = f"""<section class="oned">
<div class="sechead"><div class="eyebrow">THE 1D PROJECTION</div>
<h2>The backstory as one scroll</h2></div>
<p class="note">The whole tree flattened to a single reading, endpoint first, necessity
unwinding to 2027 — the order is derived from the coordinates alone (Collection
ascending, then Volume and Section descending, then Book, Chapter, Scroll), so any
reader can regenerate it from the addresses. Branch-canopy steps (Collection 51+)
read last, as an appendix: valuable, and not load-bearing.</p>
{''.join(entries)}
</section>"""

    # ---- compact node index for the projection machinery
    index = [{"i": n["id"], "c": n["coord"], "n": n["name"], "e": n["era"],
              "s": n["start"], "en": n["end"],
              "p": n.get("power_w"), "cv": n.get("curve")}
             for n in nodes]
    index_json = json.dumps(index)

    page = HEAD_TEMPLATE.replace("__THEMES__", themes)
    page = page.replace("__TOTAL__", str(total))
    page = page.replace("__SUBTITLE__", html.escape(tree["subtitle"]))
    page = page.replace("__ENDPOINT__", endpoint_html)
    page = page.replace("__SPINE__", spine_html)
    page = page.replace("__ERAS__", "".join(eras_html))
    page = page.replace("__ONED__", oned_html)
    page = page.replace("__INDEX_JSON__", index_json)
    page = page.replace("__PAGE_JS__", PAGE_JS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page)
    print(f"wrote {OUT} ({len(page)} bytes, {total} nodes)")


HEAD_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>The Kardashev 2.0 Tech Tree — Singularity Watch</title>
<meta name="description" content="The backstory of The Exocortex of 2130: a 9D-addressed dependency tree of every technology from 2027 to a Type II civilization, with falsifiable completion criteria and community completion claims submitted with evidence.">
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
body { margin:0; padding:36px 5vw 72px; background:var(--bg); color:var(--fg);
       font-family:'Emise', arial, helvetica, sans-serif; line-height:1.5; }
h1 { font-family:var(--headingfont); font-weight:400; font-size:3em; margin:.1em 0; }
h2 { font-family:var(--headingfont); font-weight:400; font-size:1.85em; margin:.1em 0; }
h3 { margin:0; font-size:1.15em; }
a { color:var(--link); } a:hover { color:var(--linkhover); }
.toprow { display:flex; justify-content:space-between; align-items:flex-start; gap:16px; flex-wrap:wrap; }
#theme-toggle { background:var(--input); color:var(--fg); border:1px solid var(--line);
  border-radius:999px; padding:6px 14px; cursor:pointer; font:inherit; }
.sub { color:var(--dim); max-width:60em; }
.eyebrow { color:var(--accent); letter-spacing:.12em; font-size:.85em; }
.sechead { margin-top:44px; border-bottom:2px solid var(--accent); padding-bottom:6px; }
.note { color:var(--dim); }
.dim { color:var(--dim); }
.cta { border:1px solid var(--accent); background:var(--ctabg); border-radius:10px; padding:16px 20px; }
.node { border:1px solid var(--line); background:var(--panel); border-radius:10px;
  padding:16px 20px; margin:14px 0; }
.node.claimed { border-color:var(--completed); }
.node.flash { outline:3px solid var(--accent); outline-offset:2px; }
.nodehead { display:flex; justify-content:space-between; align-items:baseline; gap:12px; flex-wrap:wrap; }
.window { color:var(--accent); font-weight:700; white-space:nowrap; }
.coord { font-family:ui-monospace, monospace; color:var(--accent); margin:.2em 0; font-size:1.05em; }
.coordsm { font-family:ui-monospace, monospace; font-size:.88em; color:var(--accent); }
.chips { margin:.3em 0; }
.chip { display:inline-block; border:1px solid var(--line); border-radius:999px;
  padding:1px 9px; font-size:.82em; margin-right:4px; color:var(--dim); }
.chip.spine { border-color:var(--accent); color:var(--accent); font-weight:700; }
.chip.branch { border-style:dashed; }
.chip.power { color:var(--fg); }
.unlocks { margin:.5em 0; }
.criterion { margin:.4em 0; }
.deps { color:var(--dim); margin:.3em 0; font-size:.95em; }
.links { margin:.3em 0; font-size:.95em; }
.subs { margin-top:12px; border-top:1px dashed var(--line); padding-top:8px; }
.subshead { color:var(--dim); font-size:.9em; letter-spacing:.06em; margin:.2em 0; }
.subnode { background:var(--bg); margin:10px 0 10px 18px; padding:12px 16px; }
.subnode h3 { font-size:1.02em; }
.progress { border:1px solid var(--line); border-radius:8px; padding:10px 14px; margin:.6em 0; }
.progresshead { display:flex; justify-content:space-between; font-weight:700; }
.progresshead .basis { color:var(--dim); font-weight:400; font-size:.85em;
  text-transform:uppercase; letter-spacing:.08em; }
.bar { background:var(--input); border-radius:999px; height:14px; margin:.5em 0; overflow:hidden; }
.bar .fill { background:linear-gradient(90deg, var(--bar1, var(--accent)), var(--bar2, var(--accent)));
  height:100%; border-radius:999px; }
.measure { margin:.2em 0; font-size:.92em; }
.badge { display:inline-block; background:var(--completed); color:var(--badgefg);
  border-radius:999px; padding:2px 10px; font-size:.85em; font-weight:700; }
.claims { margin:.5em 0; }
.claim { border-left:3px solid var(--completed); padding:2px 0 2px 10px; margin:.4em 0; }
.claim .who { font-weight:700; }
.claim .when { color:var(--dim); font-size:.9em; }
.claimbtn { background:var(--accent); color:var(--accentfg); border:0; border-radius:999px;
  padding:7px 16px; cursor:pointer; font:inherit; margin-top:.4em; }
.claimform { margin-top:.6em; display:grid; gap:.5em; max-width:34em; }
.claimform[hidden] { display:none; }
.claimform label { display:grid; gap:.2em; font-size:.95em; color:var(--dim); }
.claimform input { background:var(--input); color:var(--fg); border:1px solid var(--line);
  border-radius:6px; padding:8px 10px; font:inherit; }
.claimmsg { color:var(--in_progress); }
.epgrid { display:grid; grid-template-columns:repeat(auto-fit, minmax(300px, 1fr)); gap:14px; }
.epcard { border:1px solid var(--line); background:var(--panel); border-radius:10px; padding:14px 18px; }
.navpanel, .projpanel { border:1px solid var(--line); background:var(--panel);
  border-radius:10px; padding:16px 20px; margin:14px 0; }
.navrow { display:flex; gap:10px; flex-wrap:wrap; align-items:end; margin:.5em 0; }
.navrow label { display:grid; gap:.2em; font-size:.9em; color:var(--dim); }
.navrow select, .navrow input { background:var(--input); color:var(--fg);
  border:1px solid var(--line); border-radius:6px; padding:7px 9px; font:inherit; }
.navrow button { background:var(--accent); color:var(--accentfg); border:0;
  border-radius:999px; padding:7px 14px; cursor:pointer; font:inherit; }
.rungs button { background:var(--input); color:var(--fg); border:1px solid var(--line);
  border-radius:999px; padding:5px 12px; cursor:pointer; font:inherit; margin:2px; }
.rungs button.on { background:var(--accent); color:var(--accentfg); }
.projgroup { margin:.4em 0 .4em 1em; font-size:.95em; }
.projgroup .gkey { font-family:ui-monospace, monospace; color:var(--accent); font-weight:700; }
svg.chart { width:100%; height:auto; background:var(--bg); border:1px solid var(--line); border-radius:8px; }
svg.chart text { fill:var(--dim); font-size:11px; }
svg.chart .pt { fill:var(--accent); cursor:pointer; }
.oneline { margin:.55em 0; }
.onecrit { color:var(--dim); font-size:.92em; }
footer { margin-top:56px; color:var(--dim); border-top:1px solid var(--line); padding-top:14px; }
</style>
</head>
<body>
<header class="top">
  <div class="toprow"><div><div class="eyebrow">SINGULARITY WATCH</div>
  <h1>The Kardashev 2.0 Tech Tree</h1></div>
  <button id="theme-toggle" type="button" aria-label="Switch between light and dark theme">Light / Dark</button></div>
  <p class="sub">__SUBTITLE__</p>
  <p class="sub">Every step below carries a 9D phext coordinate — its canonical address.
  The coordinate is the interface: it tells you the step's era, whether it is spine or
  branch, its domain, its backchain depth from 2130, its window, and how much stands on
  it, before you read a word. Projections downward (to 2D charts and the 1D scroll) are
  views of this same addressed object; they lose dimensions, never identity.</p>
  <p class="sub"><a href="/">← Singularity Watch</a> · <a href="/kardashev.html">Climb the Kardashev Ladder</a></p>
  <div class="cta"><strong>Claimed:</strong> <span id="claimed-count">…</span> of __TOTAL__ steps
  claimed complete. <span class="note">Anyone may mark a step complete by submitting a
  claim with an evidence link — a URL to a verifiable result. Claims are shown as
  submitted, with their evidence; they are community claims, not editorially verified fact.
  (Build progress — the programme's own measured state — is shown separately, on the
  steps that carry a bar.)</span>
  <span class="note" id="claims-state"></span></div>
</header>

__ENDPOINT__

__SPINE__

<section class="navwrap">
<div class="sechead"><div class="eyebrow">NAVIGATION</div><h2>Move through the 9D space</h2></div>
<div class="navpanel">
  <div class="navrow">
    <label>Jump to coordinate
      <input id="jump-input" size="24" placeholder="1.1.1/1.1.1/1.1.1" autocomplete="off"></label>
    <button type="button" id="jump-btn">Jump</button>
    <span class="note" id="jump-msg" role="status"></span>
  </div>
  <div class="navrow">
    <label>Library — era
      <select id="f-era"><option value="">all</option></select></label>
    <label>Shelf — necessity
      <select id="f-shelf"><option value="">all</option>
        <option value="spine">spine (necessary)</option>
        <option value="branch">branch (canopy)</option></select></label>
    <label>Series — domain
      <select id="f-domain"><option value="">all</option></select></label>
    <label>Collection — depth from 2130
      <select id="f-depth"><option value="">all</option>
        <option value="backchain">on the backchain (1–50)</option>
        <option value="canopy">branch canopy (51+)</option></select></label>
    <button type="button" id="f-clear">Show all</button>
    <span class="note" id="f-count" role="status"></span>
  </div>
  <p class="note">Stepping: pick an era to walk its Library slice; follow any step's
  “Depends on” and “Required by” coordinate links to traverse prerequisite chains —
  each hop is a move in the addressed space, and the address in the URL bar
  (#node-…) is the step's slug, which always resolves to the same coordinate.</p>
</div>
<div class="projpanel">
  <h3>Projections — the ladder down</h3>
  <p class="note">9D is the object. Each rung below drops axes and renders what
  survives: grouped indexes (8D–3D), two charts (2D), and the backstory scroll (1D,
  at the foot of this page). A step in any projection still carries its full
  coordinate; selecting it returns you to its exact address.</p>
  <div class="rungs" id="rungs"></div>
  <div id="proj-out"></div>
  <h3 style="margin-top:1em">2D — power × time</h3>
  <p class="note">The quantified spine as a chart: the three curves, and every
  power-claiming step plotted at its end year and wattage. Click a point to jump
  to its address.</p>
  <div id="chart-power"></div>
  <h3 style="margin-top:1em">2D — era × backchain depth</h3>
  <div id="chart-depth"></div>
</div>
</section>

__ERAS__

__ONED__

<footer>The Kardashev 2.0 Tech Tree — Singularity Watch. The necessary thread runs
phext substrate → personal AGI → ranch compute → autonomous construction → heavy launch →
the Moon → Mercury → the first swarm elements → 1% → star lifting → 10% → Kardashev 2.0 —
and beside it, the persistence thread the endpoint is built from: substrate-surviving
identity → memory integrity → succession → every world line carried.
Completion claims are submitted by visitors with evidence links and are stored as
claims, not verdicts. The tree's data, validator, and worked logic live in the
singularity-watch repository (tech-tree/). <a href="/">Back to Singularity Watch</a>.</footer>

<script>
"use strict";
var INDEX = __INDEX_JSON__;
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
function jumpTo(id) {
  var el = document.getElementById('node-' + id);
  if (!el) return false;
  el.style.display = '';
  el.scrollIntoView({ behavior: 'smooth', block: 'start' });
  el.classList.add('flash');
  setTimeout(function () { el.classList.remove('flash'); }, 2400);
  try { history.replaceState(null, '', '#node-' + id); } catch (e) {}
  return true;
}
$all('[data-jump]').forEach(function (a) {
  a.addEventListener('click', function () {
    var id = a.getAttribute('data-jump');
    var card = document.getElementById('node-' + id);
    if (card && card.style.display === 'none') { clearFilters(); }
  });
});

// ---------- claims (dynamic; rendered with textContent only)
var API = '/tech-tree/api';
function renderClaims(claims) {
  var byNode = {};
  claims.forEach(function (c) { (byNode[c.node] = byNode[c.node] || []).push(c); });
  $all('[data-claims-for]').forEach(function (box) {
    var list = byNode[box.getAttribute('data-claims-for')] || [];
    box.textContent = '';
    if (!list.length) return;
    var card = box.closest('.node');
    if (card) card.classList.add('claimed');
    var badge = document.createElement('span');
    badge.className = 'badge';
    badge.textContent = 'Claimed complete — evidence submitted';
    box.appendChild(badge);
    list.forEach(function (c) {
      var div = document.createElement('div');
      div.className = 'claim';
      var who = document.createElement('span');
      who.className = 'who';
      who.textContent = c.claimant;
      var link = document.createElement('a');
      link.href = c.evidence;
      link.rel = 'noopener noreferrer';
      link.textContent = 'evidence';
      var when = document.createElement('span');
      when.className = 'when';
      when.textContent = ' · ' + String(c.ts || '').slice(0, 10);
      div.appendChild(who);
      div.appendChild(document.createTextNode(' — '));
      div.appendChild(link);
      div.appendChild(when);
      box.appendChild(div);
    });
  });
  document.getElementById('claimed-count').textContent = String(Object.keys(byNode).length);
}
function loadClaims() {
  fetch(API + '/claims').then(function (r) {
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
$all('[data-claim-toggle]').forEach(function (btn) {
  btn.addEventListener('click', function () {
    var form = document.querySelector('[data-claim-form="' + btn.getAttribute('data-claim-toggle') + '"]');
    if (form) form.hidden = !form.hidden;
  });
});
$all('[data-claim-form]').forEach(function (form) {
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var msg = $('.claimmsg', form);
    var body = {
      node: form.getAttribute('data-claim-form'),
      claimant: form.claimant.value.trim(),
      evidence: form.evidence.value.trim()
    };
    msg.textContent = 'Submitting…';
    fetch(API + '/claim', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    }).then(function (r) {
      return r.json().then(function (data) { return { ok: r.ok, data: data }; });
    }).then(function (res) {
      if (!res.ok) throw new Error(res.data.error || 'submission rejected');
      msg.textContent = 'Claim recorded — thank you. It is shown as a claim, with its evidence.';
      form.reset();
      form.hidden = true;
      loadClaims();
    }).catch(function (err) {
      msg.textContent = 'Could not record the claim: ' + err.message;
    });
  });
});
loadClaims();

// ---------- 9D navigation: coordinate jump + axis filters
function coordParts(coord) {
  return coord.split('/').reduce(function (acc, g) { return acc.concat(g.split('.')); }, [])
    .map(function (x) { return parseInt(x, 10); });
}
var byCoord = {}, byId = {};
INDEX.forEach(function (n) { byCoord[n.c] = n; byId[n.i] = n; });
function parseCoordInput(raw) {
  raw = raw.trim();
  if (byId[raw]) return raw;
  var nums = raw.replace(/\//g, '.').split('.').filter(function (s) { return s !== ''; })
    .map(function (s) { return parseInt(s, 10); });
  if (nums.length !== 9 || nums.some(isNaN)) return null;
  var key = nums.slice(0, 3).join('.') + '/' + nums.slice(3, 6).join('.') + '/' + nums.slice(6, 9).join('.');
  return byCoord[key] ? byCoord[key].i : null;
}
document.getElementById('jump-btn').addEventListener('click', function () {
  var msg = document.getElementById('jump-msg');
  var id = parseCoordInput(document.getElementById('jump-input').value);
  if (id && jumpTo(id)) { msg.textContent = 'At ' + byId[id].c + ' — ' + byId[id].n + '.'; }
  else { msg.textContent = 'No step at that coordinate.'; }
});

// axis filters
var eraSel = document.getElementById('f-era');
[1, 2, 3, 4, 5].forEach(function (e) {
  var o = document.createElement('option');
  o.value = 'era-' + e;
  o.textContent = 'Era ' + ['I', 'II', 'III', 'IV', 'V'][e - 1];
  eraSel.appendChild(o);
});
var domSel = document.getElementById('f-domain');
var domains = {};
$all('.node').forEach(function (c) { domains[c.getAttribute('data-domain')] = true; });
Object.keys(domains).sort().forEach(function (d) {
  var o = document.createElement('option');
  o.value = d; o.textContent = d;
  domSel.appendChild(o);
});
function applyFilters() {
  var era = eraSel.value, shelf = document.getElementById('f-shelf').value,
      dom = domSel.value, depth = document.getElementById('f-depth').value, shown = 0;
  $all('.node').forEach(function (card) {
    var ok = (!era || card.getAttribute('data-era') === era)
      && (!shelf || card.getAttribute('data-shelf') === shelf)
      && (!dom || card.getAttribute('data-domain') === dom);
    if (ok && depth) {
      var col = parseInt(card.getAttribute('data-collection'), 10);
      ok = depth === 'backchain' ? col <= 50 : col >= 51;
    }
    card.style.display = ok ? '' : 'none';
    if (ok) shown++;
  });
  document.getElementById('f-count').textContent = 'Showing ' + shown + ' of ' + INDEX.length + ' steps.';
}
function clearFilters() {
  eraSel.value = ''; document.getElementById('f-shelf').value = '';
  domSel.value = ''; document.getElementById('f-depth').value = '';
  applyFilters();
}
[eraSel, domSel, document.getElementById('f-shelf'), document.getElementById('f-depth')]
  .forEach(function (s) { s.addEventListener('change', applyFilters); });
document.getElementById('f-clear').addEventListener('click', clearFilters);
applyFilters();

// ---------- projections: grouped rungs 8D..3D (views of the same object)
var AXES = ['Library', 'Shelf', 'Series', 'Collection', 'Volume', 'Book', 'Chapter', 'Section', 'Scroll'];
function prefixKey(parts, k) {
  var p = parts.slice(0, k);
  var s = p.slice(0, 3).join('.');
  if (k > 3) s += '/' + p.slice(3, Math.min(k, 6)).join('.');
  if (k > 6) s += '/' + p.slice(6, k).join('.');
  return s;
}
function renderRung(k) {
  var out = document.getElementById('proj-out');
  out.textContent = '';
  var groups = {};
  INDEX.forEach(function (n) {
    var key = prefixKey(coordParts(n.c), k);
    (groups[key] = groups[key] || []).push(n);
  });
  var note = document.createElement('p');
  note.className = 'note';
  note.textContent = k + 'D view — grouped by ' + AXES.slice(0, k).join(' · ') +
    '. Every entry keeps its full 9D coordinate; selecting one returns you to its address.';
  out.appendChild(note);
  var keys = Object.keys(groups);
  keys.sort(function (a, b) {
    var pa = a.replace(/\//g, '.').split('.').map(Number), pb = b.replace(/\//g, '.').split('.').map(Number);
    for (var i = 0; i < Math.min(pa.length, pb.length); i++) { if (pa[i] !== pb[i]) return pa[i] - pb[i]; }
    return pa.length - pb.length;
  });
  keys.forEach(function (key) {
    var div = document.createElement('div');
    div.className = 'projgroup';
    var head = document.createElement('span');
    head.className = 'gkey';
    head.textContent = key + '…';
    div.appendChild(head);
    div.appendChild(document.createTextNode(' — ' + groups[key].length + ' steps: '));
    groups[key].forEach(function (n, idx) {
      if (idx) div.appendChild(document.createTextNode(' · '));
      var a = document.createElement('a');
      a.href = '#node-' + n.i;
      a.textContent = n.c + ' ' + n.n;
      a.addEventListener('click', function () { jumpTo(n.i); });
      div.appendChild(a);
    });
    out.appendChild(div);
  });
}
var rungs = document.getElementById('rungs');
[8, 7, 6, 5, 4, 3].forEach(function (k) {
  var b = document.createElement('button');
  b.type = 'button';
  b.textContent = k + 'D';
  b.addEventListener('click', function () {
    $all('button', rungs).forEach(function (x) { x.classList.remove('on'); });
    b.classList.add('on');
    renderRung(k);
  });
  rungs.appendChild(b);
});
var hint = document.createElement('span');
hint.className = 'note';
hint.textContent = ' 9D is the card space itself, above and below; the 1D projection is the scroll at the foot of the page.';
rungs.appendChild(hint);

// ---------- 2D charts (SVG; points keep their coordinates)
var SVGNS = 'http://www.w3.org/2000/svg';
function svgEl(tag, attrs) {
  var el = document.createElementNS(SVGNS, tag);
  for (var k in attrs) el.setAttribute(k, attrs[k]);
  return el;
}
function exoW(year) { return 4000 * Math.pow(1.00137, (year - 2027) * 365.25); }
function civW(year) { return 2.0e13 * Math.pow(1.03, year - 2026); }
function swarmW(year) {
  var anchors = [[2085, exoW(2085)], [2105, 3.828e24], [2125, 3.828e25], [2130, 3.828e26]];
  if (year <= 2085) return exoW(year);
  for (var i = 1; i < anchors.length; i++) {
    if (year <= anchors[i][0]) {
      var f = (year - anchors[i - 1][0]) / (anchors[i][0] - anchors[i - 1][0]);
      return Math.pow(10, Math.log10(anchors[i - 1][1]) + f * (Math.log10(anchors[i][1]) - Math.log10(anchors[i - 1][1])));
    }
  }
  return 3.828e26;
}
(function powerChart() {
  var W = 920, H = 430, L = 64, R = 16, T = 14, B = 34;
  var x0 = 2027, x1 = 2130, y0 = 3, y1 = 26.7;
  var X = function (yr) { return L + (yr - x0) / (x1 - x0) * (W - L - R); };
  var Y = function (w) { return T + (y1 - Math.log10(w)) / (y1 - y0) * (H - T - B); };
  var svg = svgEl('svg', { 'class': 'chart', viewBox: '0 0 ' + W + ' ' + H, role: 'img' });
  [2040, 2060, 2080, 2100, 2120].forEach(function (yr) {
    svg.appendChild(svgEl('line', { x1: X(yr), y1: T, x2: X(yr), y2: H - B, stroke: 'var(--line)' }));
    var t = svgEl('text', { x: X(yr) - 12, y: H - 12 }); t.textContent = yr; svg.appendChild(t);
  });
  [6, 12, 18, 24].forEach(function (e) {
    svg.appendChild(svgEl('line', { x1: L, y1: Y(Math.pow(10, e)), x2: W - R, y2: Y(Math.pow(10, e)), stroke: 'var(--line)' }));
    var t = svgEl('text', { x: 6, y: Y(Math.pow(10, e)) + 4 }); t.textContent = '10^' + e + ' W'; svg.appendChild(t);
  });
  var sun = svgEl('line', { x1: L, y1: Y(3.828e26), x2: W - R, y2: Y(3.828e26), stroke: 'var(--accent)', 'stroke-dasharray': '5 4' });
  svg.appendChild(sun);
  var st = svgEl('text', { x: W - 190, y: Y(3.828e26) - 6 }); st.textContent = 'solar luminosity'; svg.appendChild(st);
  function curve(fn, from, to, color, label, lx, ly) {
    var pts = [];
    for (var yr = from; yr <= to; yr += 2) pts.push(X(yr) + ',' + Y(fn(yr)));
    pts.push(X(to) + ',' + Y(fn(to)));
    svg.appendChild(svgEl('polyline', { points: pts.join(' '), fill: 'none', stroke: color, 'stroke-width': 2 }));
    var t = svgEl('text', { x: lx, y: ly }); t.textContent = label; svg.appendChild(t);
  }
  curve(exoW, 2027, 2085, 'var(--accent)', 'Exocortex curve', X(2044), Y(exoW(2044)) - 10);
  curve(swarmW, 2085, 2130, 'var(--accent)', 'swarm schedule', X(2108), Y(swarmW(2108)) + 18);
  curve(civW, 2027, 2070, 'var(--dim)', 'civilization curve', X(2052), Y(civW(2052)) + 16);
  INDEX.forEach(function (n) {
    if (!n.p) return;
    var c = svgEl('circle', { 'class': 'pt', cx: X(n.en), cy: Y(n.p), r: 4.5 });
    var title = document.createElementNS(SVGNS, 'title');
    title.textContent = n.c + ' ' + n.n + ' — ' + n.p + ' W (' + n.cv + ' curve, by ' + n.en + ')';
    c.appendChild(title);
    c.addEventListener('click', function () { jumpTo(n.i); });
    svg.appendChild(c);
  });
  document.getElementById('chart-power').appendChild(svg);
})();
(function depthChart() {
  var W = 920, H = 300, L = 64, R = 16, T = 14, B = 30;
  var maxC = 58;
  var X = function (c) { return L + (c - 1) / (maxC - 1) * (W - L - R); };
  var Y = function (era) { return T + (era - 0.5) / 5 * (H - T - B); };
  var svg = svgEl('svg', { 'class': 'chart', viewBox: '0 0 ' + W + ' ' + H, role: 'img' });
  for (var era = 1; era <= 5; era++) {
    svg.appendChild(svgEl('line', { x1: L, y1: Y(era), x2: W - R, y2: Y(era), stroke: 'var(--line)' }));
    var t = svgEl('text', { x: 8, y: Y(era) + 4 }); t.textContent = 'Era ' + ['I', 'II', 'III', 'IV', 'V'][era - 1]; svg.appendChild(t);
  }
  [1, 10, 20, 30, 40, 50].forEach(function (c) {
    var t = svgEl('text', { x: X(c) - 6, y: H - 10 }); t.textContent = 'C=' + c; svg.appendChild(t);
  });
  var cap = svgEl('text', { x: X(51), y: 12 }); cap.textContent = 'canopy 51+ →'; svg.appendChild(cap);
  var jitter = {};
  INDEX.forEach(function (n) {
    var col = coordParts(n.c)[3];
    var key = n.e + ':' + col;
    jitter[key] = (jitter[key] || 0) + 1;
    var off = ((jitter[key] % 5) - 2) * 3.2;
    var c = svgEl('circle', { 'class': 'pt', cx: X(Math.min(col, maxC)), cy: Y(parseInt(n.e.split('-')[1], 10)) + off, r: 3.4 });
    var title = document.createElementNS(SVGNS, 'title');
    title.textContent = n.c + ' ' + n.n;
    c.appendChild(title);
    c.addEventListener('click', function () { jumpTo(n.i); });
    svg.appendChild(c);
  });
  document.getElementById('chart-depth').appendChild(svg);
})();
"""


if __name__ == "__main__":
    main()
