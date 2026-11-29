#!/usr/bin/env python3
"""Civ III F6 layout for the frozen Kardashev tree (task 32.5.10/7.5.10/6.5.9).

Computes tile placement for the 50 anchor nodes of the frozen 232-node
tree: per era panel, columns = dependency depth (longest path over the
anchor graph, sub prereqs mapped to their parent anchor), rows =
barycenter ordering against prerequisite/dependent neighbours so
related tiles sit adjacent and arrow crossings are minimised.

Layout is data ABOUT the graph, never a mutation of it: tree.json is
read-only here. Output: layout.json, validated before it is written
(every anchor placed exactly once, no shared cell in a panel, every
prerequisite edge classified as in-era (drawn) or cross-era (marked)).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FROZEN_SHA = "b8406ab2280b521d4d30aaeb83ad0390edd6f2ae83450f2512983ae83ca2cba5"


def anchor_of(nodes, nid):
    n = nodes[nid]
    return n["part_of"] if n.get("part_of") else nid


def compute(tree):
    nodes = {n["id"]: n for n in tree["nodes"]}
    anchors = [n for n in tree["nodes"] if not n.get("part_of")]
    # anchor-level prerequisite edges (subs mapped to parent anchors, deduped)
    pre = {}
    for a in anchors:
        ps = []
        for p in a["prereqs"]:
            pa = anchor_of(nodes, p)
            if pa != a["id"] and pa not in ps:
                ps.append(pa)
        pre[a["id"]] = ps
    dep = {a["id"]: [] for a in anchors}
    for a in anchors:
        for p in pre[a["id"]]:
            dep[p].append(a["id"])
    # depth = longest path from a root over the anchor graph
    depth = {}

    def d(nid):
        if nid not in depth:
            depth[nid] = 0 if not pre[nid] else 1 + max(d(p) for p in pre[nid])
        return depth[nid]

    for a in anchors:
        d(a["id"])
    tiles = {}
    edges_in, edges_cross = [], []
    for a in anchors:
        for p in pre[a["id"]]:
            e = {"from": p, "to": a["id"]}
            if nodes[p]["era"] == a["era"]:
                edges_in.append(e)
            else:
                e["from_era"] = nodes[p]["era"]
                e["to_era"] = a["era"]
                edges_cross.append(e)
    for era in tree["eras"]:
        eid = era["id"]
        mem = [a for a in anchors if a["era"] == eid]
        dmin = min(depth[a["id"]] for a in mem)
        cols = {}
        for a in mem:
            cols.setdefault(depth[a["id"]] - dmin, []).append(a["id"])
        row = {}
        # initial order per column: start year, then name
        for c in sorted(cols):
            cols[c].sort(key=lambda i: (nodes[i]["start"], nodes[i]["name"]))
            for r, nid in enumerate(cols[c]):
                row[nid] = r
        # barycenter sweeps: order each column by the mean row of its
        # already-placed neighbours (prereqs left, dependents right)
        for _ in range(8):
            for c in sorted(cols):
                def bary(nid):
                    ns = [row[p] for p in pre[nid] if nodes[p]["era"] == eid]
                    ns += [row[x] for x in dep[nid] if nodes[x]["era"] == eid]
                    return (sum(ns) / len(ns)) if ns else row[nid]
                cols[c].sort(key=lambda i: (bary(i), nodes[i]["start"], nodes[i]["name"]))
                for r, nid in enumerate(cols[c]):
                    row[nid] = r
        for c, members in cols.items():
            for r, nid in enumerate(members):
                tiles[nid] = {"era": eid, "col": c + 1, "row": r + 1,
                              "depth": depth[nid]}
    # ---- validation
    assert len(tiles) == len(anchors) == 50, (len(tiles), len(anchors))
    cells = {}
    for nid, t in tiles.items():
        key = (t["era"], t["col"], t["row"])
        assert key not in cells, f"cell collision {key}: {cells.get(key)} vs {nid}"
        cells[key] = nid
    total_edges = sum(len(pre[a["id"]]) for a in anchors)
    assert len(edges_in) + len(edges_cross) == total_edges, \
        (len(edges_in), len(edges_cross), total_edges)
    return {"tiles": tiles, "edges_in": edges_in, "edges_cross": edges_cross,
            "depths": depth}


def main():
    import hashlib
    raw = (HERE / "tree.json").read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == FROZEN_SHA, f"tree.json is not the frozen artifact: {sha}"
    tree = json.loads(raw)
    lay = compute(tree)
    out = {"source_tree_sha256": sha,
           "note": "Layout data for the Civ III F6 rendering of the frozen "
                   "232-node tree. Tiles are the 50 anchors; subs render in "
                   "the detail drawer under their anchor.",
           "tiles": lay["tiles"], "edges_in": lay["edges_in"],
           "edges_cross": lay["edges_cross"]}
    (HERE / "layout.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"layout.json: {len(out['tiles'])} tiles, "
          f"{len(out['edges_in'])} in-era edges, "
          f"{len(out['edges_cross'])} cross-era edges — VALID")


if __name__ == "__main__":
    sys.exit(main())
