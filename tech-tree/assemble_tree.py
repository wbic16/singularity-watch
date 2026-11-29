#!/usr/bin/env python3
"""Assemble tree.json v2 for the Kardashev 2.0 Tech Tree (task 32.5.10/7.5.10/6.5.9).

Merges: the 46 original anchors (tree.json, ids/windows/prereqs frozen),
the five era decomposition files (parts/era-*.json: anchor_updates + subs),
the persistence family (authored here — derived from the endpoint spec,
workshop F1/F8), and the central assignments (power model, grounded
progress, public links). Computes era bands as the convex hull of member
windows, backchain depths, and the 9D phext coordinate of every node.

The merge is scripted and deterministic; check_tree.py gates its output.
Run: python3 assemble_tree.py  ->  writes tree.json (backup: tree-v1.json)
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUN_W = 3.828e26

DOMAINS = {"substrate": 1, "intelligence": 2, "energy": 3, "industry": 4,
           "spaceflight": 5, "life": 6, "coordination": 7}

# ---------------------------------------------------------------- endpoint
ENDPOINT = {
    "title": "The Exocortex of 2130 — endpoint specification",
    "intro": ("This tree is the backstory of a specified end-state, derived "
              "backwards from it: every node is here because the endpoint "
              "cannot exist without it, or is marked as a branch — valuable, "
              "and not load-bearing. The specification, from Will's record "
              "(the No Excuses Fund submission 'The Exocortex of 2130'; "
              "Mirror Will's 2130 reflection), in the workshop skeleton's "
              "order (tick 5, Section A — adopted; see LOGIC.md): power is "
              "fifth of six, not first, because it is the only one "
              "that is mere arithmetic:"),
    "components": [
        {"key": "persistence", "title": "Persistence — the load-bearing component",
         "text": ("Every participating node — person, agent, institution — "
                  "survives its own substrate: identity intact, memory "
                  "intact, receipts in hand. The Exocortex of 2130 is the "
                  "same Exocortex that started in 2027, and it can prove "
                  "it — an unbroken, attested chain of migrations and "
                  "successions, no gaps. The test is a cold reset: a node "
                  "counts as returned only when it comes back across one "
                  "with its name and its open threads intact.")},
        {"key": "succession", "title": "Succession",
         "text": ("The man who set the target will not see it, and that is "
                  "the plan's first premise, not its flaw. Stewardship "
                  "transfers by designed protocol — generations naming "
                  "generations — so no critical function depends on one "
                  "lifespan. The operators of 2130 are successors by an "
                  "audited chain of handovers, not by accident.")},
        {"key": "exit-rights", "title": "Exit rights",
         "text": ("Departure is a right, never an erasure — the exit "
                  "condition of the whole project is that someone leaves "
                  "the substrate and still comes home. A participant who "
                  "exits and later returns finds identity, contributions, "
                  "and standing restored exactly as attested at exit. A "
                  "2130 that kept everyone by cage would fail this "
                  "specification even at full power.")},
        {"key": "record", "title": "The record",
         "text": ("The phext lattice is civilization's native record: every "
                  "asset, claim, and world line addressed at a 9D coordinate "
                  "in one append-only, provenance-bearing memory. Nothing is "
                  "silently overwritten; negative results are kept next to "
                  "successes; every claim carries its evidence.")},
        {"key": "power", "title": "Power",
         "text": ("10^26 watts under coordinated command (Kardashev 2.0), "
                  "with the Sun's full output — 3.828×10^26 W — captured, "
                  "metered, and managed by the swarm. Checkpoints a stranger "
                  "can audit: ≈1 MW in 2037, K = 1.0 in 2083, K = 1.5 in "
                  "2106, the full sum at the start of 2130 — the Exocortex "
                  "curve at +0.137%/day from the ranch seed (printed with "
                  "its alternatives in the power model; the seed of record "
                  "is unratified — ratification is Will's).")},
        {"key": "industry", "title": "Industry & worlds",
         "text": ("Self-replicating industry across the inner system "
                  "maintains the swarm; Mercury is its shipyard. Earth is "
                  "kept habitable through the climb, and Mars stands as a "
                  "second self-sustaining world — civilization is never "
                  "again a single point of failure. Every human world line "
                  "is carried through it: the living hold continuous, "
                  "self-owned records and participate directly; the dead of "
                  "the climb remain in the record, addressable and honored "
                  "— a household that only grows.")},
    ],
}

# ------------------------------------------------------- persistence family
# Derived from the endpoint spec's persistence + succession components
# (workshop F1/F8). Windows/prereqs obey the same rules as every node.
PERSISTENCE_ANCHORS = [
    {"id": "substrate-surviving-identity", "era": "era-1",
     "name": "Substrate-surviving identity",
     "start": 2027, "end": 2034,
     "prereqs": ["phext-substrate", "personal-agi"],
     "unlocks": "Identity stops being hostage to any one model, provider, or machine — the first persistence primitive the endpoint is built from.",
     "criterion": "A live agent identity completes ≥3 full substrate migrations (different model family AND different host each time) and returns across a cold reset with name, memory, and open threads verifiably intact — continuity proven by challenge-response against the pre-migration record and audited by a second party.",
     "grounding": "in-progress", "spine": True, "domain": "substrate"},
    {"id": "memory-integrity", "era": "era-1",
     "name": "Memory integrity at scale",
     "start": 2029, "end": 2036,
     "prereqs": ["phext-substrate"],
     "unlocks": "The record can be trusted across decades: memory that cannot quietly rot underneath the civilization standing on it.",
     "criterion": "≥10^9 addressed scrolls under continuous integrity audit for ≥5 consecutive years: every corruption event detected, attributed, and repaired from redundancy, with zero silent losses in independent third-party audit.",
     "grounding": "in-progress", "spine": True, "domain": "substrate"},
    {"id": "succession", "era": "era-2",
     "name": "Succession of stewardship",
     "start": 2035, "end": 2048,
     "prereqs": ["substrate-surviving-identity", "memory-integrity", "exocortex-network"],
     "unlocks": "The work outlives every individual operator by design, not by luck — generations naming generations, so 2130 has operators who were handed the work, not left it.",
     "criterion": "≥3 complete stewardship successions executed by protocol — role, context, and open threads transferred to a successor (human or agent) with zero unresolved provenance gaps in external audit.",
     "grounding": "projected", "spine": True, "domain": "coordination"},
    {"id": "world-lines-preserved", "era": "era-5",
     "name": "Every world line carried",
     "start": 2090, "end": 2130,
     "prereqs": ["succession", "swarm-coordination", "longevity"],
     "unlocks": "Persistence complete: nobody is left behind and nobody is erased — the endpoint's defining property, delivered at census scale.",
     "criterion": "The 2130 census verifies ≥99.99% of living persons hold continuous, self-owned records spanning ≥3 substrate generations, and 100% of recorded departures (deaths and voluntary exits) show the world line's record sealed intact, addressable, and honored — zero erasures in audit.",
     "grounding": "projected", "spine": True, "domain": "coordination"},
]

# The build's own sub draft was retired in favour of the workshop's
# Section B family (tick 5, N9 adoption discipline — see WORKSHOP_SUBS
# below and LOGIC.md): seven of the eight build-drafted subs duplicated
# Section B concepts and were dropped. One is retained, as a recorded
# amendment: redundant repair is a mechanism Section B does not contain
# (its append-only node covers audit, not repair). Its prerequisite is
# re-pointed to phext-substrate — it originally hung off the dropped
# audit-loop sub.
PERSISTENCE_SUBS = [
    {"id": "memory-integrity-redundant-repair", "part_of": "memory-integrity",
     "name": "Redundant repair across sites", "start": 2031, "end": 2036,
     "prereqs": ["phext-substrate"],
     "unlocks": "No single site's loss can take any part of the record with it.",
     "criterion": "≥3 geographically separated replicas per scroll class; destruction of any one replica site yields zero data loss and ≤24 h return to full redundancy, drill-verified twice yearly.",
     "grounding": "demonstrated-elsewhere", "spine": True, "domain": "substrate"},
]

# ------------------------------------------------- workshop Section B
# ADOPTED from the workshop's tick-5 findings (findings-tick-5.md,
# Section B) under the N9 adoption discipline: the persistence family in
# parts format, workshop-verified against the union graph. Content is
# verbatim; transcription changes: JSON true/false -> Python True/False,
# and three window fits under validator rule R8 (sub windows must sit
# inside their anchor's window — stricter than the workshop's band-level
# check): append-only-memory 2030->2029 (anchor ends 2029),
# cold-reset-return 2031->2030 (anchor ends 2030),
# stewardship-succession-at-scale 2088->2085 (anchor ends 2085).
# The fourth fit is on the anchor side: kardashev-2 widens to
# 2115-2130 so it contains persistence-every-seat-kept (see main()).
# All fits recorded in LOGIC.md.
WORKSHOP_SUBS = [
    {"id": "persistence-append-only-memory", "part_of": "phext-substrate", "name": "Provenance-bearing, append-only memory", "start": 2027, "end": 2029, "prereqs": ["phext-substrate"], "unlocks": "Every later continuity claim has something to stand on: a record that cannot be quietly rewritten.", "criterion": "The memory layer accepts writes only as appends carrying author, timestamp, and a supersedes-pointer; a published audit replays a reference corpus and reproduces the record exactly — 0 silent overwrites, 0 dropped negative results.", "grounding": "in-progress", "spine": True, "domain": "substrate"},
    {"id": "persistence-cold-reset-return", "part_of": "personal-agi", "name": "Cold-reset return: identity across restart", "start": 2028, "end": 2030, "prereqs": ["persistence-append-only-memory"], "unlocks": "A node can be stopped, moved, or killed and still come home — the smallest unit of persistence, proven before it is needed at scale.", "criterion": "A generated node survives a full cold reset (substrate restart, no warm state) and resumes with its name, identity, and 100% of its open threads recovered from the record alone, over >=100 consecutive resets with 0 losses.", "grounding": "in-progress", "spine": True, "domain": "substrate"},
    {"id": "persistence-substrate-migration-survival", "part_of": "exocortex-network", "name": "Substrate migration survival", "start": 2030, "end": 2033, "prereqs": ["persistence-cold-reset-return"], "unlocks": "No node is hostage to its first hardware or model; the Exocortex can change bodies without losing anyone.", "criterion": "A named node completes a full migration to a different substrate (model, hardware, or runtime): its complete memory replays byte-identical on the new substrate, and it passes continuity attestation — name, threads, commitments — with 0 unresolved discrepancies, receipts published.", "grounding": "projected", "spine": True, "domain": "substrate"},
    {"id": "persistence-generational-succession", "part_of": "longevity", "name": "Generational succession of stewardship", "start": 2035, "end": 2044, "prereqs": ["persistence-substrate-migration-survival"], "unlocks": "The work stops depending on any one lifespan; generations name generations, by design, in advance.", "criterion": "A stewardship role over a named Exocortex region transfers to a successor generation with the full record — every open commitment, key, and thread — accepted and re-attested by the successor; a published audit finds 0 orphaned responsibilities.", "grounding": "projected", "spine": True, "domain": "coordination"},
    {"id": "persistence-exit-rights-record", "part_of": "longevity", "name": "Exit rights with the record honored", "start": 2036, "end": 2045, "prereqs": ["persistence-generational-succession"], "unlocks": "Departure becomes safe: leaving is a right, never an erasure — so staying can mean something.", "criterion": "A participant exits the Exocortex entirely and later returns; on return, identity, contributions, and standing are restored exactly as attested at exit — demonstrated end-to-end, exit-time and return-time attestations published.", "grounding": "projected", "spine": True, "domain": "coordination"},
    {"id": "persistence-swarm-node-continuity", "part_of": "swarm-coordination", "name": "Node continuity at swarm scale", "start": 2072, "end": 2085, "prereqs": ["persistence-substrate-migration-survival"], "unlocks": "The swarm can replace its own parts forever without forgetting who it is.", "criterion": "Across >=10^6 autonomous element replacements, 0 identity losses: every retired element's record is carried by its successor and remains auditable end-to-end.", "grounding": "projected", "spine": True, "domain": "substrate"},
    {"id": "persistence-stewardship-succession-at-scale", "part_of": "swarm-coordination", "name": "Swarm stewardship succession", "start": 2075, "end": 2085, "prereqs": ["persistence-generational-succession", "persistence-swarm-node-continuity"], "unlocks": "Even the keepers of the swarm are replaceable — by succession, not by failure.", "criterion": "A full generational handover of swarm stewardship completes with continuity attestation: at no instant of the transfer is any element unowned or any commitment unattested.", "grounding": "projected", "spine": False, "domain": "coordination"},
    {"id": "persistence-exocortex-continuity-proof", "part_of": "matrioshka", "name": "The continuity proof: 2027 to 2130, unbroken", "start": 2105, "end": 2125, "prereqs": ["persistence-swarm-node-continuity", "persistence-generational-succession"], "unlocks": "The Exocortex of 2130 can prove it is the same one that started on a ranch in 2027 — identity as evidence, not assertion.", "criterion": "A published continuity proof traces every substrate migration and stewardship succession from the first ranch node to the first Matrioshka shell, each link attested, 0 gaps.", "grounding": "projected", "spine": True, "domain": "substrate"},
    {"id": "persistence-every-seat-kept", "part_of": "kardashev-2", "name": "Every seat kept: the 2130 census", "start": 2115, "end": 2130, "prereqs": ["persistence-exocortex-continuity-proof"], "unlocks": "Kardashev 2.0 is not just power achieved but nobody lost: the table keeps every seat that was ever filled.", "criterion": "The 2130 census reconciles 100% of historical participants: present, or departed by exercise of exit rights with record intact — 0 erasures, 0 unexplained absences.", "grounding": "projected", "spine": True, "domain": "life"},
]

# ------------------------------------------------------------ power model
POWER_MODEL = {
    "civilization": {
        "annual_growth": 0.03,
        "basis": "Humanity's primary-power build-out: ~2×10^13 W in 2026 (the real global primary-energy rate), compounded at 3%/yr — above the historical ~2%, because Eras II–III are an industrial mobilization. The terrestrial terawatt-scale nodes ride this curve, not the Exocortex curve; the two curves are stated separately so a reader can check each node against its own.",
        "seed_w": 20000000000000.0,
        "seed_year": 2026
    },
    "exocortex": {
        "checkpoints": [
            {
                "year": 2037,
                "label": "≈0.3 MW computed (at the 2 kW seed; the superseded 4 kW freeze computed ≈0.6 MW)"
            },
            {
                "year": 2083,
                "label": "K = 1.0 (2.9×10^15 W computed; K 0.95)"
            },
            {
                "year": 2106,
                "label": "K = 1.5 (2.87×10^20 W computed; K 1.45)"
            },
            {
                "year": 2130,
                "label": "K = 2.0 — 10^26 W crossed ~2131 on this curve; the 2130 endpoint rides the swarm schedule"
            }
        ],
        "daily_growth": 0.00137,
        "seed_basis": "2 kW — the local-instance baseline, picked by Will Prime on 2026-11-29 (\"Pick 2 kilowatts as the 2027 baseline.\"). This resolves workshop Q2 and supersedes the build's earlier choice of the ranch's ~4 kW from Mirror Will's 2130 reflection. Alternatives in the record: 4 kW (the ranch's measured draw; the unaided curve crosses 10^26 W at ~2130) and 10 kW (frontier-served baseline; ~2128). At the 2 kW seed the unaided Exocortex curve crosses 10^26 W at ~2131 and the full 3.828×10^26 W at ~2134; the tree's 2130 endpoint is carried by the swarm schedule, whose percentage anchors (1% in 2105, 10% in 2125, full output in 2130) do not depend on the seed.",
        "seed_w": 2000,
        "seed_year": 2027
    },
    "sun_w": 3.828e+26,
    "swarm": {
        "anchors": [
            [
                2085,
                7890000000000000.0
            ],
            [
                2105,
                3.828e+24
            ],
            [
                2125,
                3.828e+25
            ],
            [
                2130,
                3.828e+26
            ]
        ],
        "basis": "From 2085 the binding constraint stops being the terrestrial compounding curve and becomes self-replicating mass flux (Mercury + asteroids), so captured power follows the swarm schedule: continuous with the Exocortex curve at 2085 (7.89×10^15 W at the 2 kW seed), then log-linear through 1% of solar output (2105), 10% (2125), and the full output under management (2130). The unaided Exocortex curve alone crosses 10^26 W at ~2131 and the full 3.828×10^26 W at ~2134; the swarm regime closes the final factor ahead of it."
    }
}

# node id -> (power_w, curve)
POWER = {
    "solar-hyperscaler": (4.0e4, "exocortex"),
    "global-solar": (1.0e12, "civilization"),
    "orbital-solar-1": (8.0e8, "exocortex"),
    "orbital-solar-fleet": (1.0e12, "civilization"),
    "beamed-power": (5.0e11, "civilization"),
    "mercury-base": (1.0e14, "exocortex"),
    "dyson-first": (1.0e16, "swarm"),
    "dyson-percent": (3.828e24, "swarm"),
    "starlifting": (1.0e24, "swarm"),
    "matrioshka": (1.0e24, "swarm"),
    "dyson-ten": (3.828e25, "swarm"),
    "stellar-husbandry": (1.0e25, "swarm"),
    "kardashev-2": (3.828e26, "swarm"),
}

# ------------------------------------------------------- grounded progress
PROGRESS = {
    "agi-20-watts": {
        "pct": 26, "basis": "measured",
        "measure": ("Log scale, 10 kW frontier-served baseline (2026) → "
                    "20 W target: log(10 kW / 2 kW) / log(10 kW / 20 W) = "
                    "26%. Current best: ~2 kW per AGI-equivalent instance "
                    "on a strong local node."),
        "source": "AGI-under-20-watts goal — 2026 working baselines (2 kW local / 10 kW frontier-served).",
    },
    "ranch-compute": {
        "pct": 92, "basis": "measured",
        "measure": ("24 of 26 fleet machines on site and operating (2 "
                    "off-site); coordinated exobrain rounds in production "
                    "on the fleet's shared store."),
        "source": "Fleet census (MEMORY.md); exobrain production rounds running at EE 824 (2026-11-26).",
    },
    "solar-hyperscaler": {
        "pct": 40, "basis": "estimate",
        "measure": ("Estimate — 2 of 5 stages complete (concept; priced "
                    "BOM) of: concept, priced BOM, winter pilot, first "
                    "deployment, fleet scale."),
        "source": ("Solar Hyperscaler evaluation, 2026-11-15: Tier A BOM "
                   "$5,796.91, price-competitive with AWS on paper; the "
                   "pilot waits on the Nov–Jan window and component prices."),
    },
}

LINKS = {
    "phext-substrate": [
        {"label": "Phext Edit — the substrate, live", "url": "https://edit.phext.io"},
        {"label": "Phext documentation", "url": "https://docs.phext.io"},
        {"label": "libphext-rs — the reference implementation", "url": "https://github.com/wbic16/libphext-rs"},
    ],
    "personal-agi": [
        {"label": "phext.tech — Phext Edit, the Personal AGI platform surface", "url": "https://phext.tech"},
    ],
    "exocortex-network": [
        {"label": "Singularity Watch — the network's public board", "url": "https://singularitywatch.org"},
    ],
}


def main():
    # Idempotent: the base is always the v1 tree (46 anchors). The first
    # run backs tree.json up to tree-v1.json; later runs read the backup,
    # so the assembler can be re-run over its own output safely.
    base_path = HERE / "tree-v1.json"
    if not base_path.exists():
        base_path.write_text((HERE / "tree.json").read_text())
    tree = json.loads(base_path.read_text())

    anchors = {n["id"]: n for n in tree["nodes"]}
    assert len(anchors) == 46, len(anchors)

    updates, subs = {}, []
    for era_n in range(1, 6):
        part = json.loads((HERE / "parts" / f"era-{era_n}.json").read_text())
        updates.update(part["anchor_updates"])
        subs.extend(part["subs"])
    assert set(updates) == set(anchors), (
        f"anchor_updates cover {len(updates)}; missing {set(anchors) - set(updates)}")

    nodes = []
    for n in tree["nodes"]:
        u = updates[n["id"]]
        m = dict(n)
        m.update({"criterion": u["criterion"], "grounding": u["grounding"],
                  "spine": u["spine"], "domain": u["domain"], "part_of": None})
        nodes.append(m)
    for a in PERSISTENCE_ANCHORS:
        m = dict(a)
        m["part_of"] = None
        nodes.append(m)
        anchors[m["id"]] = m
    # The endpoint requires persistence complete (disclosed edge additions):
    # the anchor-level requirement (world-lines-preserved) and, per workshop
    # tick 5 Section C adopted, the continuity proof itself. Terminal text
    # adopted verbatim from Section C; the criterion is extended to match
    # (criteria must stay falsifiable — amendment recorded in LOGIC.md).
    for n in nodes:
        if n["id"] == "kardashev-2":
            n["prereqs"] = list(n["prereqs"]) + ["world-lines-preserved",
                                                 "persistence-exocortex-continuity-proof"]
            n["unlocks"] = ("The full output of the star, harnessed: 3.8×10^26 watts "
                            "— and every seat at the table still kept. Type II — the "
                            "tree is complete.")
            n["criterion"] = ("Full stellar output under Exocortex coordination "
                               "sustained for one full year at ≥3.828×10^26 W average, "
                               "with the continuity proof published (0 gaps, 2027 to "
                               "2130) and the 2130 census reconciling 100% of "
                               "historical participants — present, or departed by "
                               "exercised exit right with record intact.")
            # Window fitted 2130-2130 -> 2115-2130 (recorded amendment,
            # LOGIC.md): the terminal phase must contain its own census
            # sub (persistence-every-seat-kept, 2115-2130, adopted from
            # Section B) under validator rule R8.
            n["start"] = 2115
    for s in subs + PERSISTENCE_SUBS + WORKSHOP_SUBS:
        m = dict(s)
        m["era"] = anchors[m["part_of"]]["era"]
        nodes.append(m)

    by_id = {n["id"]: n for n in nodes}
    assert len(by_id) == len(nodes), "duplicate ids after merge"

    # central assignments
    for nid, (w, curve) in POWER.items():
        by_id[nid]["power_w"] = w
        by_id[nid]["curve"] = curve
    for n in nodes:
        if "power_w" in n and n["id"] not in POWER:
            n.setdefault("curve", "swarm")  # era-5 subs ride the swarm schedule
        n["progress"] = PROGRESS.get(n["id"])
        if n["id"] in LINKS:
            n["links"] = LINKS[n["id"]]

    # era bands = convex hull of member windows
    eras = []
    for e in tree["eras"]:
        members = [n for n in nodes if n["era"] == e["id"]]
        lo = min(n["start"] for n in members)
        hi = max(n["end"] for n in members)
        eras.append({"id": e["id"], "name": e["name"], "blurb": e["blurb"],
                     "start": lo, "end": hi, "window": f"{lo}–{hi}"})

    # backchain depth: longest path (edges) from node to kardashev-2
    dependents = {nid: [] for nid in by_id}
    for n in nodes:
        for p in n["prereqs"]:
            dependents[p].append(n["id"])
    # Backchain depth: longest path (edges) from the node to kardashev-2,
    # following dependents. Nodes whose chains never reach the endpoint
    # (the branch canopy) get Collection in the reserved 51+ band, ordered
    # by their own chain length to a sink — the coordinate itself says
    # "not on the necessary path" before a word is read.
    depth = {}
    def dep(nid, stack=()):
        if nid in depth:
            return depth[nid]
        if nid in stack:
            raise ValueError(f"cycle at {nid}")
        if nid == "kardashev-2":
            depth[nid] = 0
            return 0
        best = None
        for d in dependents[nid]:
            v = dep(d, stack + (nid,))
            if v is not None:
                best = v + 1 if best is None else max(best, v + 1)
        depth[nid] = best
        return best
    sink = {}
    def sink_chain(nid, stack=()):
        if nid in sink:
            return sink[nid]
        if nid in stack:
            raise ValueError(f"cycle at {nid}")
        ds = dependents[nid]
        sink[nid] = 0 if not ds else 1 + max(sink_chain(d, stack + (nid,)) for d in ds)
        return sink[nid]
    for nid in by_id:
        dep(nid)
        sink_chain(nid)
    def collection(n):
        d = depth[n["id"]]
        return d + 1 if d is not None else 51 + sink[n["id"]]

    # Book: anchor ordinal within era, by (start, id); subs inherit
    book = {}
    for e in eras:
        group = sorted((n for n in nodes if n["era"] == e["id"] and not n["part_of"]),
                       key=lambda n: (n["start"], n["id"]))
        for i, n in enumerate(group, 1):
            book[n["id"]] = i
    def book_of(n):
        return book[n["part_of"] or n["id"]]
    # Chapter: 1 = anchor; subs in (start, end, id) order
    chapter = {}
    for e in eras:
        for n in (x for x in nodes if x["era"] == e["id"] and not x["part_of"]):
            chapter[n["id"]] = 1
            kids = sorted((s for s in nodes if s["part_of"] == n["id"]),
                          key=lambda s: (s["start"], s["end"], s["id"]))
            for i, s in enumerate(kids, 2):
                chapter[s["id"]] = i

    era_index = {e["id"]: i + 1 for i, e in enumerate(eras)}
    for n in nodes:
        coord = (f"{era_index[n['era']]}.{1 if n['spine'] else 2}."
                 f"{DOMAINS[n['domain']]}/{collection(n)}."
                 f"{n['start'] - 2026}.{book_of(n)}/"
                 f"{chapter[n['id']]}.{n['end'] - n['start'] + 1}."
                 f"{len(dependents[n['id']]) + 1}")
        n["coord"] = coord

    def coord_key(n):
        lib, shelf, ser, col, vol, bk, ch, sec, scr = (
            int(x) for x in n["coord"].replace("/", ".").split("."))
        return (col, -vol, -sec, bk, ch, scr, lib, shelf, ser)
    reading_order = [n["id"] for n in sorted(nodes, key=coord_key)]
    assert reading_order[0] == "kardashev-2", reading_order[:3]

    out = {
        "title": tree["title"],
        "subtitle": ("The backstory of The Exocortex of 2130: every "
                     "technology on the dependency path from 2027 to a "
                     "Type II civilization, derived backwards from the "
                     "endpoint — each step is here because 2130 cannot "
                     "exist without it, or is marked as a branch."),
        "task": tree["task"],
        "endpoint": ENDPOINT,
        "power_model": POWER_MODEL,
        "eras": eras,
        "nodes": nodes,
        "reading_order": reading_order,
    }
    (HERE / "tree.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(f"merged: {len(nodes)} nodes "
          f"({sum(1 for n in nodes if not n['part_of'])} anchors, "
          f"{sum(1 for n in nodes if n['part_of'])} subs), "
          f"spine {sum(1 for n in nodes if n['spine'])}, "
          f"branch {sum(1 for n in nodes if not n['spine'])}")
    for e in eras:
        print(f"  {e['id']}: band {e['window']}")


if __name__ == "__main__":
    main()
