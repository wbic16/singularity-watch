#!/usr/bin/env python3
"""Validate the Kardashev 2.0 Tech Tree (task 32.5.10/7.5.10/6.5.9).

THE RULE SET (published in tech-tree/LOGIC.md; this file is the
executable form — if the two disagree, the build is broken):

R1  Identity & fields: node ids unique; every node carries id, name,
    era, start, end, prereqs, unlocks, criterion, grounding, spine,
    domain, coord, progress (the progress key is reserved on every
    node; null means no grounded bar).
R2  Graph integrity: every prerequisite exists; no self-prerequisite;
    the graph is acyclic.
R3  Windows: -1000000 <= start <= end <= 2130 for every node. (The
    floor was 2027 until the prehistory extension, task
    30.10.8/12.10.16/10.11.15, EE 1951: the trunk runs to -400000.
    The old floor was the tree's scope, not a law of the model; the
    ceiling 2130 still binds — the endpoint has not moved. The floor
    is set at -1000000 so the axis has headroom without pretending
    precision about deep time.)
R4  Start order: a node never starts before any prerequisite starts.
R5  End rule (directed): a node's window may not end before any
    prerequisite's window ends.
R6  Era bands: each era's band [start, end] contains every member
    node's window, and the band equals the convex hull of its members'
    windows (bands are computed from members, never asserted).
R7  Honesty fields: criterion non-empty on every node; grounding in
    {built, in-progress, demonstrated-elsewhere, projected}; spine a
    boolean; domain in the seven-cluster taxonomy.
R8  Decomposition: every sub-node's part_of names an anchor in the
    same era; the sub's window lies inside its anchor's window;
    anchors have part_of null.
R9  Coordinates: every node carries a 9D phext coordinate
    (library.shelf.series / collection.volume.book /
    chapter.section.scroll), unique across the tree, and equal to the
    coordinate recomputed from the tree's structure (era, spine,
    domain, backchain depth or canopy band, window, anchor book,
    chapter, duration, dependents) — see LOGIC.md for the axis map.
R10 Power spine: with the tree's printed power model, every node's
    power_w is <= the value at its end year of the curve it rides
    (exocortex / civilization / swarm); the swarm percentage anchors
    are exact (1% and 10% of 3.828e26 W; the endpoint equals it); the
    Exocortex curve's checkpoints are recomputed and printed.
R11 Progress: a non-null progress is {pct in 0..100, measure
    non-empty, basis in {measured, estimate}, source non-empty}, and
    appears only on nodes grounded built or in-progress (bars are for
    actively-built items).
R12 The 1D projection: reading_order contains every node exactly
    once, starts at the endpoint, and equals the order derived from
    the coordinates alone (Collection asc, Volume desc, Section desc,
    Book, Chapter, Scroll, Library, Shelf, Series).
R13 Endpoint: the endpoint specification object is present with all
    six components (persistence, succession, exit-rights, record,
    power, industry — the workshop skeleton's five, tick 5 Section A,
    plus industry, retained by recorded amendment: see LOGIC.md).
R14 Compute law (the branch, added with the prehistory extension,
    task 30.10.8/12.10.16/10.11.15): the tree carries a compute_model
    stating one geometric law, cores(year) = base_cores x
    2^((year - base_year) / doubling_years). Every node carrying a
    "cores" field must sit within 10% of the law at its start year,
    and every anchor in the model must sit within 10% of the law at
    its anchor year. The anchors are Will's spec numbers (~11 cores
    386-class, ~21 Pentium-class, ~500 in 2026, 1,000 by 2033); the
    law is the single exponential that fits them, and this rule is
    what keeps the branch's arithmetic honest instead of decorative.

Reports (not failures): leaf nodes (nothing depends on them), the
critical path, node counts by era / spine / grounding.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GROUNDINGS = {"built", "in-progress", "demonstrated-elsewhere", "projected"}
DOMAINS = {"substrate": 1, "intelligence": 2, "energy": 3, "industry": 4,
           "spaceflight": 5, "life": 6, "coordination": 7}
REQUIRED = ("id", "name", "era", "start", "end", "prereqs", "unlocks",
            "criterion", "grounding", "spine", "domain", "coord", "progress")


def curve_value(model, curve, year):
    if curve == "exocortex":
        e = model["exocortex"]
        days = 365.25 * (year - e["seed_year"])
        return e["seed_w"] * (1 + e["daily_growth"]) ** days
    if curve == "civilization":
        c = model["civilization"]
        return c["seed_w"] * (1 + c["annual_growth"]) ** (year - c["seed_year"])
    if curve == "swarm":
        anchors = model["swarm"]["anchors"]
        if year <= anchors[0][0]:
            return curve_value(model, "exocortex", year)
        for (y0, v0), (y1, v1) in zip(anchors, anchors[1:]):
            if year <= y1:
                f = (year - y0) / (y1 - y0)
                return math.exp(math.log(v0) + f * (math.log(v1) - math.log(v0)))
        return anchors[-1][1]
    raise ValueError(curve)


def main():
    tree = json.loads((HERE / "tree.json").read_text())
    nodes = tree["nodes"]
    by_id = {n["id"]: n for n in nodes}
    eras = {e["id"]: e for e in tree["eras"]}
    problems = []

    # R1
    if len(by_id) != len(nodes):
        problems.append("R1: duplicate node ids")
    for n in nodes:
        for f in REQUIRED:
            if f not in n:
                problems.append(f"R1: {n.get('id', '?')} missing field {f}")
    # R2/R3/R4/R5
    for n in nodes:
        if n["era"] not in eras:
            problems.append(f"R2: {n['id']}: unknown era {n['era']}")
        if not (-1000000 <= n["start"] <= n["end"] <= 2130):
            problems.append(f"R3: {n['id']}: window {n['start']}-{n['end']} out of -1000000..2130")
        for p in n["prereqs"]:
            if p == n["id"]:
                problems.append(f"R2: {n['id']}: self-prerequisite")
                continue
            if p not in by_id:
                problems.append(f"R2: {n['id']}: dangling prerequisite {p}")
                continue
            q = by_id[p]
            if n["start"] < q["start"]:
                problems.append(f"R4: {n['id']} starts {n['start']} before prereq {p} starts {q['start']}")
            if n["end"] < q["end"]:
                problems.append(f"R5: {n['id']} ends {n['end']} before prereq {p} ends {q['end']}")
    depth = {}
    def d(nid, stack=()):
        if nid in depth:
            return depth[nid]
        if nid in stack:
            problems.append(f"R2: cycle at {nid}")
            return 0
        ps = by_id[nid]["prereqs"]
        depth[nid] = 1 + max((d(p, stack + (nid,)) for p in ps), default=0)
        return depth[nid]
    for nid in by_id:
        d(nid)
    # R6
    for e in tree["eras"]:
        members = [n for n in nodes if n["era"] == e["id"]]
        if not members:
            problems.append(f"R6: era {e['id']} has no members")
            continue
        lo = min(n["start"] for n in members)
        hi = max(n["end"] for n in members)
        if (e["start"], e["end"]) != (lo, hi):
            problems.append(f"R6: era {e['id']} band {e['start']}-{e['end']} != member hull {lo}-{hi}")
        for n in members:
            if n["start"] < e["start"] or n["end"] > e["end"]:
                problems.append(f"R6: {n['id']} window {n['start']}-{n['end']} outside era band {e['window']}")
    # R7/R8
    for n in nodes:
        if not (n.get("criterion") or "").strip():
            problems.append(f"R7: {n['id']}: empty criterion")
        if n.get("grounding") not in GROUNDINGS:
            problems.append(f"R7: {n['id']}: bad grounding {n.get('grounding')!r}")
        if not isinstance(n.get("spine"), bool):
            problems.append(f"R7: {n['id']}: spine not boolean")
        if n.get("domain") not in DOMAINS:
            problems.append(f"R7: {n['id']}: bad domain {n.get('domain')!r}")
        po = n.get("part_of")
        if po is None:
            continue
        parent = by_id.get(po)
        if parent is None:
            problems.append(f"R8: {n['id']}: part_of {po} not found")
            continue
        if parent.get("part_of") is not None:
            problems.append(f"R8: {n['id']}: part_of {po} is itself a sub-node")
        if parent["era"] != n["era"]:
            problems.append(f"R8: {n['id']}: era differs from anchor {po}")
        if n["start"] < parent["start"] or n["end"] > parent["end"]:
            problems.append(f"R8: {n['id']} window {n['start']}-{n['end']} outside anchor {po} window {parent['start']}-{parent['end']}")
    # R9 — recompute coordinates from structure
    dependents = {nid: [] for nid in by_id}
    for n in nodes:
        for p in n["prereqs"]:
            dependents[p].append(n["id"])
    reach = {}
    def dep(nid, stack=()):
        if nid in reach:
            return reach[nid]
        if nid in stack:
            return None
        if nid == "kardashev-2":
            reach[nid] = 0
            return 0
        best = None
        for dn in dependents[nid]:
            v = dep(dn, stack + (nid,))
            if v is not None:
                best = v + 1 if best is None else max(best, v + 1)
        reach[nid] = best
        return best
    sink = {}
    def sink_chain(nid, stack=()):
        if nid in sink:
            return sink[nid]
        if nid in stack:
            return 0
        ds = dependents[nid]
        sink[nid] = 0 if not ds else 1 + max(sink_chain(x, stack + (nid,)) for x in ds)
        return sink[nid]
    for nid in by_id:
        dep(nid)
        sink_chain(nid)
    era_index = {e["id"]: i + 1 for i, e in enumerate(tree["eras"])}
    book = {}
    for e in tree["eras"]:
        group = sorted((n for n in nodes if n["era"] == e["id"] and not n.get("part_of")),
                       key=lambda n: (n["start"], n["id"]))
        for i, n in enumerate(group, 1):
            book[n["id"]] = i
    chapter = {}
    for n in nodes:
        if not n.get("part_of"):
            chapter[n["id"]] = 1
    for n in nodes:
        if not n.get("part_of"):
            kids = sorted((s for s in nodes if s.get("part_of") == n["id"]),
                          key=lambda s: (s["start"], s["end"], s["id"]))
            for i, s in enumerate(kids, 2):
                chapter[s["id"]] = i
    seen_coords = {}
    for n in nodes:
        r = reach[n["id"]]
        collection = r + 1 if r is not None else 51 + sink[n["id"]]
        expect = (f"{era_index[n['era']]}.{1 if n['spine'] else 2}."
                  f"{DOMAINS[n['domain']]}/{collection}."
                  f"{n['start'] - 2026}.{book[n.get('part_of') or n['id']]}/"
                  f"{chapter[n['id']]}.{n['end'] - n['start'] + 1}."
                  f"{len(dependents[n['id']]) + 1}")
        if n["coord"] != expect:
            problems.append(f"R9: {n['id']}: coord {n['coord']} != recomputed {expect}")
        if n["coord"] in seen_coords:
            problems.append(f"R9: coord {n['coord']} shared by {seen_coords[n['coord']]} and {n['id']}")
        seen_coords[n["coord"]] = n["id"]
    # R10
    model = tree["power_model"]
    sun = model["sun_w"]
    for n in nodes:
        if "power_w" in n:
            curve = n.get("curve")
            if curve not in ("exocortex", "civilization", "swarm"):
                problems.append(f"R10: {n['id']}: power_w without a valid curve")
                continue
            avail = curve_value(model, curve, n["end"])
            if n["power_w"] > avail * (1 + 1e-9):
                problems.append(f"R10: {n['id']}: claims {n['power_w']:.3e} W on curve {curve}, "
                                f"which reaches only {avail:.3e} W by {n['end']}")
    for nid, frac in (("dyson-percent", 0.01), ("dyson-ten", 0.10), ("kardashev-2", 1.0)):
        want = frac * sun
        got = by_id[nid].get("power_w")
        if got is None or abs(got - want) > want * 1e-9:
            problems.append(f"R10: {nid} power_w {got} != {frac} x sun ({want:.4e})")
    e = model["exocortex"]
    def exoc(year):
        return curve_value(model, "exocortex", year)
    def kval(year):
        return (math.log10(exoc(year)) - 6) / 10
    print(f"power checkpoints (seed {e['seed_w']:.0f} W, +{e['daily_growth']*100:.3f}%/day, "
          f"doubling {math.log(2)/math.log(1+e['daily_growth']):.0f} d): "
          f"2037 {exoc(2037):.2e} W · 2083 K {kval(2083):.2f} · 2106 K {kval(2106):.2f} · "
          f"2130 {exoc(2130):.2e} W (K {kval(2130):.2f})")
    # R14 — the branch's compute law
    cm = tree.get("compute_model")
    if cm is None:
        problems.append("R14: tree carries no compute_model")
    else:
        def law(year):
            return cm["base_cores"] * 2 ** ((year - cm["base_year"])
                                            / cm["doubling_years"])
        for a in cm.get("anchors", []):
            want = law(a["year"])
            if abs(a["cores"] - want) > 0.10 * want:
                problems.append(f"R14: anchor {a['class']} claims {a['cores']} cores "
                                f"at {a['year']}, law gives {want:.1f}")
        for n in nodes:
            if "cores" in n:
                want = law(n["start"])
                if abs(n["cores"] - want) > 0.10 * want:
                    problems.append(f"R14: {n['id']}: claims {n['cores']} cores at "
                                    f"{n['start']}, law gives {want:.1f}")
        print(f"compute law (branch): cores = {cm['base_cores']} x "
              f"2^((year-{cm['base_year']})/{cm['doubling_years']}) — "
              + ", ".join(f"{a['year']}: {a['cores']} claimed / {law(a['year']):.0f} law"
                          for a in cm.get("anchors", [])))
    # R11
    for n in nodes:
        pr = n.get("progress")
        if pr is None:
            continue
        if not (isinstance(pr.get("pct"), int) and 0 <= pr["pct"] <= 100):
            problems.append(f"R11: {n['id']}: bad progress pct")
        if not (pr.get("measure") or "").strip():
            problems.append(f"R11: {n['id']}: progress without a stated measure")
        if pr.get("basis") not in ("measured", "estimate"):
            problems.append(f"R11: {n['id']}: progress basis must be measured|estimate")
        if not (pr.get("source") or "").strip():
            problems.append(f"R11: {n['id']}: progress without a source")
        if n["grounding"] not in ("built", "in-progress"):
            problems.append(f"R11: {n['id']}: progress bar on a {n['grounding']} node")
    # R12
    def coord_key(n):
        parts = [int(x) for x in n["coord"].replace("/", ".").split(".")]
        lib, shelf, ser, col, vol, bk, ch, sec, scr = parts
        return (col, -vol, -sec, bk, ch, scr, lib, shelf, ser)
    expect_order = [n["id"] for n in sorted(nodes, key=coord_key)]
    if tree.get("reading_order") != expect_order:
        problems.append("R12: reading_order != coordinate-derived order")
    if not tree.get("reading_order") or tree["reading_order"][0] != "kardashev-2":
        problems.append("R12: reading_order must start at the endpoint (kardashev-2)")
    # R13
    ep = tree.get("endpoint") or {}
    keys = {c.get("key") for c in ep.get("components", [])}
    for k in ("persistence", "succession", "exit-rights", "record", "power", "industry"):
        if k not in keys:
            problems.append(f"R13: endpoint specification missing component {k}")

    used = {p for n in nodes for p in n["prereqs"]}
    leaves = [nid for nid in by_id if nid not in used]
    anchors = sum(1 for n in nodes if not n.get("part_of"))
    print(f"nodes: {len(nodes)} ({anchors} anchors, {len(nodes) - anchors} subs)  "
          f"eras: {len(eras)}  spine: {sum(1 for n in nodes if n['spine'])}  "
          f"branch: {sum(1 for n in nodes if not n['spine'])}")
    print(f"grounding: " + ", ".join(
        f"{g} {sum(1 for n in nodes if n['grounding'] == g)}" for g in sorted(GROUNDINGS)))
    print(f"criteria: {sum(1 for n in nodes if (n.get('criterion') or '').strip())}/{len(nodes)}  "
          f"coordinates: {len(seen_coords)} unique  "
          f"progress bars: {sum(1 for n in nodes if n.get('progress'))}")
    print(f"leaf nodes (nothing depends on them): {len(leaves)}")
    top = max(depth, key=depth.get)
    path, cur = [], top
    while True:
        path.append(cur)
        ps = by_id[cur]["prereqs"]
        if not ps:
            break
        cur = max(ps, key=lambda p: depth[p])
    print(f"critical path ({depth[top]} deep): " + " -> ".join(reversed(path)))
    if problems:
        print(f"PROBLEMS ({len(problems)}):")
        for p in problems:
            print(" -", p)
        sys.exit(1)
    print("DAG OK: full directed rule set R1-R13 green over all nodes")


if __name__ == "__main__":
    main()
