#!/usr/bin/env python3
"""Apply Will Prime's seed decision to the frozen tree -> successor tree.

Directed change (Will, main chat, 2026-11-29 01:04 CST, verbatim):
"Pick 2 kilowatts as the 2027 baseline."

Scope of the change — power_model only; the graph (nodes, prereqs,
coords, eras, endpoint) is byte-identical to the freeze:
- exocortex.seed_w 4000 -> 2000
- exocortex.seed_basis rewritten to record the decision and print the
  alternatives with their derived crossings
- exocortex.checkpoints recomputed at the same audit years under the
  2 kW seed (validator curve_value arithmetic)
- swarm anchor at 2085 recomputed to exo(2085) under the new seed
  (the anchor is DEFINED as continuity with the Exocortex curve)
- swarm basis text updated with the recomputed numbers

The freeze rule (N13) is honored by record, not by silence: the frozen
snapshot tree-frozen-b8406ab2280b.json is untouched; this script names
the predecessor hash and the successor gets its own freeze record
(SHIP-RECORD.md).
"""
import hashlib
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_tree import curve_value  # the validator's own arithmetic

HERE = Path(__file__).resolve().parent
FROZEN_SHA = "b8406ab2280b521d4d30aaeb83ad0390edd6f2ae83450f2512983ae83ca2cba5"


def fmt_w(w):
    if w >= 1e15:
        return f"{w / 10 ** int(math.floor(math.log10(w))):.3g}×10^{int(math.floor(math.log10(w)))}"
    return f"{w:.3g}"


def main():
    raw = (HERE / "tree.json").read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == FROZEN_SHA, f"predecessor is not the frozen tree: {sha}"
    tree = json.loads(raw)
    m = tree["power_model"]
    e = m["exocortex"]
    assert e["seed_w"] == 4000
    e["seed_w"] = 2000
    e["seed_basis"] = (
        "2 kW — the local-instance baseline, picked by Will Prime on "
        "2026-11-29 (\"Pick 2 kilowatts as the 2027 baseline.\"). This "
        "resolves workshop Q2 and supersedes the build's earlier choice "
        "of the ranch's ~4 kW from Mirror Will's 2130 reflection. "
        "Alternatives in the record: 4 kW (the ranch's measured draw; "
        "the unaided curve crosses 10^26 W at ~2130) and 10 kW "
        "(frontier-served baseline; ~2128). At the 2 kW seed the "
        "unaided Exocortex curve crosses 10^26 W at ~2131 and the full "
        "3.828×10^26 W at ~2134; the tree's 2130 endpoint is carried "
        "by the swarm schedule, whose percentage anchors (1% in 2105, "
        "10% in 2125, full output in 2130) do not depend on the seed.")
    def exo(year):
        return curve_value(m, "exocortex", year)

    def kval(year):
        return (math.log10(exo(year)) - 6) / 10

    e["checkpoints"] = [
        {"year": 2037, "label": "≈0.3 MW computed (at the 2 kW seed; "
                                "the superseded 4 kW freeze computed ≈0.6 MW)"},
        {"year": 2083, "label": f"K = 1.0 ({fmt_w(exo(2083))} W computed; "
                                f"K {kval(2083):.2f})"},
        {"year": 2106, "label": f"K = 1.5 ({fmt_w(exo(2106))} W computed; "
                                f"K {kval(2106):.2f})"},
        {"year": 2130, "label": "K = 2.0 — 10^26 W crossed ~2131 on this "
                                "curve; the 2130 endpoint rides the swarm "
                                "schedule"},
    ]
    anchor2085 = exo(2085)
    m["swarm"]["anchors"][0] = [2085, float(f"{anchor2085:.3g}")]
    m["swarm"]["basis"] = (
        "From 2085 the binding constraint stops being the terrestrial "
        "compounding curve and becomes self-replicating mass flux "
        "(Mercury + asteroids), so captured power follows the swarm "
        f"schedule: continuous with the Exocortex curve at 2085 "
        f"({fmt_w(anchor2085)} W at the 2 kW seed), then log-linear "
        "through 1% of solar output (2105), 10% (2125), and the full "
        "output under management (2130). The unaided Exocortex curve "
        "alone crosses 10^26 W at ~2131 and the full 3.828×10^26 W at "
        "~2134; the swarm regime closes the final factor ahead of it.")
    out = json.dumps(tree, indent=1, ensure_ascii=False) + "\n"
    (HERE / "tree.json").write_text(out)
    new_sha = hashlib.sha256(out.encode()).hexdigest()
    print(f"successor tree.json sha256: {new_sha}")
    print(f"exo(2085) anchor: {anchor2085:.4e}")
    # graph identity check vs frozen snapshot
    frozen = json.loads((HERE / "tree-frozen-b8406ab2280b.json").read_text())
    for key in ("nodes", "eras", "endpoint", "reading_order", "subtitle", "title"):
        assert tree[key] == frozen[key], f"graph key changed: {key}"
    print("graph (nodes/eras/endpoint/reading_order) identical to freeze: OK")


if __name__ == "__main__":
    main()
