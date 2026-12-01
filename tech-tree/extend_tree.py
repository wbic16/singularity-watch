#!/usr/bin/env python3
"""Extend the Kardashev 2.0 Tech Tree (task 30.10.8/12.10.16/10.11.15,
Will's direction 2026-12-01): a prehistory trunk from controlled fire
to 1977, a branch point at the 1977 SSD breakthrough, and the
counterfactual computing industry 1977-2033 on the branch.

Discipline (from the task + the tree's own rules):
- The 232 existing nodes stay byte-identical except ADDITIVE prereq
  links where the branch joins Era I (three joins, asserted below).
- New nodes carry the same fields; coordinates and reading_order are
  recomputed with the validator's own R9/R12 algorithm (copied from
  check_tree.py) and the script asserts every pre-existing coordinate
  survives unchanged. check_tree.py remains the judge.
- Era bands are hulls of members (R6): era start/end are computed
  here from the members, never asserted by hand.
- The branch's core counts ride one stated geometric law
  (compute_model in the tree; validator R14 checks it):
  cores(year) = 11 * 2**((year - 1985) / 7.38).
"""
import copy
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOMAINS = {"substrate": 1, "intelligence": 2, "energy": 3, "industry": 4,
           "spaceflight": 5, "life": 6, "coordination": 7}

# ---------------------------------------------------------------- eras
# Appended AFTER era-1..era-5 in the eras list: the Library axis is the
# index in this list (LOGIC.md SS6), so appending keeps every existing
# coordinate stable. Display order is by band start (build_civ sorts).
NEW_ERAS = [
    {"id": "era-h1",
     "name": "Era −III — Fire, Word, and Sign",
     "blurb": "The deep foundations: energy kept, meaning transmitted, "
              "information stored outside the skull. Everything later is "
              "these three, compounded.",
     "window": "400,000–30,000 BCE"},
    {"id": "era-h2",
     "name": "Era −II — Field, City, and Script",
     "blurb": "Surplus, strangers, and records: agriculture feeds cities, "
              "cities invent writing, writing invents number — the "
              "accounting stack computation will inherit.",
     "window": "10,000 BCE – 1150 CE"},
    {"id": "era-h3",
     "name": "Era −I — Print, Method, and Steam",
     "blurb": "Text goes industrial, knowledge gets a method, and muscle "
              "is replaced by engines built to tolerances a computer "
              "will one day require.",
     "window": "1440–1850"},
    {"id": "era-0",
     "name": "Era 0 — The Electric Century",
     "blurb": "Signal separates from substance: current becomes message, "
              "then switch, then circuit, then processor. The trunk ends "
              "in 1977 with every piece of the computer present — "
              "including solid-state storage, already on the logic curve.",
     "window": "1800–1977"},
    {"id": "era-b",
     "name": "Era β — The Road Not Taken",
     "blurb": "The branch: in 1977 solid-state storage arrives at scale "
              "and the seek-bound era never happens. The transistor "
              "budget is spent on replication and on real problems — "
              "no cache towers, no speculation machinery, no 2004 "
              "power wall — until the branch's 500-core personal "
              "machines become the soil Era I grows from.",
     "window": "1977–2033 · the branch"},
]

# ---------------------------------------------------------------- nodes
# (id, name, era, start, end, domain, spine, grounding, prereqs,
#  unlocks, criterion, cores-or-None)
TRUNK = [
    ("controlled-fire", "Controlled fire", "era-h1", -400000, -100000,
     "energy", True, "demonstrated-elsewhere", [],
     "Energy on demand, at a chosen place and hour: cooking, warmth, "
     "light, and the first technology that is kept rather than found.",
     "Habitual, maintained fire at inhabited sites: ash and charcoal "
     "lenses and heat-altered stone recur across at least 3 "
     "stratigraphic layers at single sites (the Wonderwerk and Qesem "
     "record) — fire as a kept technology, not a borrowed event.",
     None),
    ("language", "Language", "era-h1", -150000, -40000,
     "coordination", True, "demonstrated-elsewhere", ["controlled-fire"],
     "Arbitrary meaning, transmitted exactly: anything one mind can "
     "form, another can receive — the first lossless channel.",
     "Fully compositional language in general use: by 40,000 BCE, "
     "populations on at least 3 continents produce pigment processing, "
     "personal ornament, and deliberate burial — behaviour that cannot "
     "spread or persist without compositional symbolic communication.",
     None),
    ("symbolic-representation", "Symbolic representation", "era-h1",
     -100000, -30000, "coordination", True, "demonstrated-elsewhere",
     ["language"],
     "Information leaves the skull: marks that stand for things, "
     "counts, and events, readable by strangers and by the future.",
     "Durable external symbols survive from at least 5 independent "
     "sites — engraved ochre, tally marks, representational art older "
     "than 30,000 years: storage of information outside any brain, "
     "the precondition of every record since.",
     None),
    ("agriculture", "Agriculture", "era-h2", -10000, -8000,
     "life", True, "demonstrated-elsewhere", ["symbolic-representation"],
     "Food on a schedule: surplus exists, so specialists can — the "
     "energy subsidy every later institution is drawn against.",
     "Domesticated cereals and pulses under cultivation in at least 3 "
     "independent centres, sustaining settlement densities no foraging "
     "economy reaches: production, storage, and surplus as standing "
     "conditions, not windfalls.",
     None),
    ("cities", "Cities", "era-h2", -6000, -3500,
     "coordination", True, "demonstrated-elsewhere", ["agriculture"],
     "Coordination beyond kinship: thousands of strangers fed, "
     "housed, taxed, and defended by administration rather than blood.",
     "Settlements of at least 10,000 inhabitants with full-time "
     "non-food specialists, monumental public works, and administered "
     "central stores — organisation at a scale no kin network carries.",
     None),
    ("writing", "Writing", "era-h2", -3400, -1500,
     "coordination", True, "demonstrated-elsewhere", ["cities"],
     "Memory that outlives and out-travels its maker: accounts first, "
     "then anything sayable — the record becomes an institution.",
     "A script records first accounts and then arbitrary utterance: "
     "administrative tablets survive in the tens of thousands and are "
     "decipherable today — durable, portable, checkable memory at "
     "civilisational scale.",
     None),
    ("positional-number", "Positional number and zero", "era-h2",
     -2000, 800, "intelligence", True, "demonstrated-elsewhere",
     ["writing"],
     "Magnitude carried by position: arithmetic stops depending on "
     "the size of the notation, so calculation itself can scale.",
     "Place-value notation in computational use (Babylonian "
     "sexagesimal place value) completed by an explicit zero treated "
     "as a number with arithmetic rules (Brahmagupta, 628 CE) — the "
     "notation every later calculating engine, human or mechanical, "
     "inherits.",
     None),
    ("paper", "Paper", "era-h2", 105, 1150,
     "substrate", True, "demonstrated-elsewhere", ["writing"],
     "A writing surface cheaper than the labour of writing: records "
     "stop being precious objects and become a medium.",
     "Paper in mass production and transcontinental use (the Cai Lun "
     "process, 105 CE; mills across Asia and into Europe by 1150): "
     "the cost of a durable page falls orders of magnitude below "
     "clay, parchment, or bamboo.",
     None),
    ("printing", "Printing", "era-h3", 1440, 1600,
     "substrate", True, "demonstrated-elsewhere",
     ["paper", "positional-number"],
     "Text replication goes industrial: identical copies in the "
     "millions, so error can be found once and fixed everywhere.",
     "Movable-type presses produce at least 10 million books within "
     "60 years of 1440 — more than the scribal output of the preceding "
     "millennium — and printed texts become the substrate the "
     "scientific literature compounds on.",
     None),
    ("scientific-method", "The scientific method", "era-h3", 1543, 1687,
     "intelligence", True, "demonstrated-elsewhere",
     ["printing", "positional-number"],
     "Claims that carry their evidence and their mathematics, "
     "corrected in public: knowledge becomes a compounding asset.",
     "Published, reproducible, mathematical accounts of nature that "
     "successors correct in print — the 1543 annus mirabilis "
     "(Copernicus, Vesalius) to the Principia (1687): a literature "
     "whose errors are found and fixed by the method itself.",
     None),
    ("industrialization", "Industrialization", "era-h3", 1712, 1850,
     "industry", True, "demonstrated-elsewhere", ["scientific-method"],
     "Inanimate prime movers and precision machine tools: making "
     "things stops being muscle-bound, and tolerances reach what "
     "calculating engines will need.",
     "Steam engines at work in the thousands, interchangeable parts "
     "in production, machine tools holding thousandths of an inch, "
     "and per-capita energy use doubling: the manufacturing base "
     "without which no electronic industry is buildable.",
     None),
    ("electricity", "Electricity", "era-0", 1800, 1880,
     "energy", True, "demonstrated-elsewhere", ["industrialization"],
     "Current on demand, quantitatively understood: energy that can "
     "carry a signal — the medium computing will be made of.",
     "Controlled current from the voltaic pile (1800) through "
     "electromagnetic induction (1831) and Maxwell's equations (1865) "
     "to dynamos and distribution networks by 1880: electricity as an "
     "engineered, measurable, deliverable quantity.",
     None),
    ("telegraphy", "Telegraphy", "era-0", 1837, 1880,
     "coordination", True, "demonstrated-elsewhere", ["electricity"],
     "Information decouples from transport: the first planetary "
     "nervous system, and the first industry whose product is signal.",
     "Commercial telegraph networks carry messages across continents "
     "in minutes, including a working transatlantic cable (1866): "
     "communication latency falls from weeks to minutes and never "
     "goes back.",
     None),
    ("vacuum-tube", "The vacuum tube", "era-0", 1904, 1925,
     "substrate", True, "demonstrated-elsewhere", ["electricity"],
     "A current controls a current: amplification and switching "
     "exist as manufacturable devices — the logic element is born.",
     "Active electronic devices in production and at war scale "
     "(Fleming's valve 1904, de Forest's Audion 1906, mass-produced "
     "tubes across First World War radio): electronic amplification "
     "and switching as catalogue parts.",
     None),
    ("transistor", "The transistor", "era-0", 1947, 1956,
     "substrate", True, "demonstrated-elsewhere", ["vacuum-tube"],
     "The switch loses its vacuum, its heater, and its fragility: "
     "electronics becomes solid-state, and cost starts its long fall.",
     "Solid-state amplification demonstrated (Bell Labs, 1947) and "
     "in commercial production, silicon included, by 1954–56: the "
     "switching element as a speck of crystal, manufacturable on the "
     "same lines that will print whole circuits.",
     None),
    ("integrated-circuit", "The integrated circuit", "era-0", 1958, 1971,
     "substrate", True, "demonstrated-elsewhere", ["transistor"],
     "The unit of manufacture becomes the system, not the component: "
     "complexity is printed, not assembled.",
     "Whole circuits fabricated as single objects (Kilby and Noyce, "
     "1958–59) and sold as standard catalogue families (TTL, then "
     "CMOS) by 1971: interconnection — the historical cost centre of "
     "electronics — collapses into the fabrication step.",
     None),
    ("semiconductor-memory", "Semiconductor memory", "era-0", 1970, 1977,
     "substrate", True, "demonstrated-elsewhere", ["integrated-circuit"],
     "Storage is already solid-state and riding the same fabrication "
     "curve as logic — the fact the 1977 branch seizes on.",
     "Semiconductor RAM in production at kilobit scale (Intel 1103, "
     "1970) displacing magnetic core in new designs: memory as a "
     "printed circuit element, its cost per bit falling on the "
     "fabrication cadence.",
     None),
    ("microprocessor", "The microprocessor", "era-0", 1971, 1977,
     "substrate", True, "demonstrated-elsewhere", ["integrated-circuit"],
     "A complete computer becomes a component: anything can contain "
     "computation, and the personal machine is now inevitable.",
     "Complete CPUs on single chips in volume production and second "
     "sourcing (4004, 1971; 8080, Z80, 6502 by 1976–77): computation "
     "as a catalogue part at consumer prices — the trunk's last gift "
     "to both timelines.",
     None),
]

BRANCH_POINT = (
    "ssd-breakthrough-1977", "The 1977 SSD breakthrough — the fork",
    "era-b", 1977, 1984, "substrate", False, "projected",
    ["semiconductor-memory", "integrated-circuit"],
    "The trunk forks: storage joins logic on the semiconductor curve "
    "in 1977, and the seek-bound, spinning-rust era never happens.",
    "By 1984 the branch's flagship machines are specified with zero "
    "rotating storage: solid-state storage ships at system scale, its "
    "cost per megabyte halves on the fabrication cadence, and random-"
    "access latency of at most 100 microseconds is the default "
    "assumption of system design — three orders of magnitude below "
    "disk seek, from the start.",
    None)

BRANCH = [
    ("zero-seek-software", "Software re-founded on instant storage",
     "era-b", 1979, 1988, "substrate", False, "projected",
     ["ssd-breakthrough-1977"],
     "Operating systems and databases designed for storage that "
     "answers at memory-adjacent latency: no seek to schedule around, "
     "ever.",
     "By 1988 the branch's flagship operating system and database "
     "are designed storage-latency-first: their published "
     "architectures contain no seek-optimisation machinery (no "
     "elevator schedulers, no defragmentation, no batching to "
     "amortise rotation), and random-read latency at most 1% of the "
     "spinning-disk baseline is a stated design assumption.",
     None),
    ("replication-doctrine", "The replication doctrine", "era-b",
     1983, 1990, "intelligence", False, "projected",
     ["microprocessor", "ssd-breakthrough-1977"],
     "The industry's constitution: spend transistors on replicating a "
     "simple, verified core and on the fabric that feeds it — never "
     "on predicting the program.",
     "By 1990 the branch's flagship processor design papers document "
     "the rule in their own numbers: at least 80% of die area is "
     "replicated cores plus interconnect and memory fabric, and 0% "
     "is speculation machinery — no speculative execution, no "
     "out-of-order machinery guessing at the future.",
     None),
    ("eleven-core-socket", "Eleven cores on a 386-class machine",
     "era-b", 1985, 1990, "substrate", False, "projected",
     ["replication-doctrine"],
     "The personal machine is born parallel: throughput, not clock, "
     "is the number that doubles.",
     "A 386-class process node ships a socket of 11 simple cores "
     "(the growth law's 1985 anchor: 11 x 2^0 = 11) at a personal-"
     "machine price, sustaining at least 85% parallel efficiency on "
     "the published throughput suite.",
     11),
    ("flat-memory-architecture", "The flat memory architecture",
     "era-b", 1988, 1996, "substrate", False, "projected",
     ["eleven-core-socket", "zero-seek-software"],
     "No towering cache hierarchies: one shallow level against a wide "
     "fabric and fast storage, because storage was never slow enough "
     "to hide.",
     "Flagship branch machines of 1996 document at most 1 hardware "
     "cache level between core and memory fabric — no L2/L3 pyramid, "
     "no coherence cathedral — with sustained random-access bandwidth "
     "per core at least 10x the actual-history 1996 baseline.",
     None),
    ("twentyone-core-pentium-class", "Twenty-one cores, Pentium-class",
     "era-b", 1992, 1997, "substrate", False, "projected",
     ["eleven-core-socket"],
     "The standard personal configuration is a small fleet: the "
     "single-thread race of actual history is never run.",
     "A Pentium-class process node ships about 21 cores per socket "
     "(the growth law at 1992: 21) as the standard personal "
     "configuration, and no branch flagship carries an out-of-order "
     "speculative core — the actual-history detour simply does not "
     "occur.",
     21),
    ("verified-systems-mainline", "Complexity spent on real problems",
     "era-b", 1996, 2004, "intelligence", False, "projected",
     ["flat-memory-architecture", "twentyone-core-pentium-class"],
     "The decade actual history burned on speculation machinery goes "
     "to correctness: capability security and verified systems as the "
     "flagship features.",
     "By 2004 the branch's flagship operating system ships with a "
     "machine-checked kernel correctness proof and capability-based "
     "isolation as defaults — the class of work actual history "
     "deferred for decades while it remediated its own architecture.",
     None),
    ("fifty-core-workstation", "The fifty-core workstation", "era-b",
     2001, 2007, "substrate", False, "projected",
     ["twentyone-core-pentium-class"],
     "Personal machines are throughput machines: a workstation is a "
     "small cluster that happens to share a socket.",
     "Workstation sockets reach about 50 cores (the growth law at "
     "2001: 49) at per-socket power no greater than the branch's 1992 "
     "flagship — the doubling arrives as cores, not as heat.",
     50),
    ("the-wall-that-wasnt", "2004: the wall that wasn't", "era-b",
     2002, 2008, "energy", False, "projected",
     ["verified-systems-mainline", "fifty-core-workstation"],
     "The branch passes 2004 without a power wall: frequency plateaus "
     "gently, throughput doubles on schedule, and nobody builds a "
     "cathedral to a wall they never hit.",
     "The branch's 2006 flagship raises delivered throughput at "
     "least 1.8x over its 2004 predecessor at equal or lower socket "
     "power, with clock-frequency growth of at most 10% — where "
     "actual history's Dennard wall ended frequency scaling and "
     "forced the speculation era, the branch's doubling comes from "
     "cores, as it always had.",
     None),
    ("hundred-core-server", "The hundred-core server", "era-b",
     2008, 2013, "substrate", False, "projected",
     ["fifty-core-workstation"],
     "Servers stop being bigger PCs and become what they always "
     "wanted to be: hundreds of simple engines behind one fabric.",
     "Server sockets reach the hundred-core class — at least 95 "
     "cores (the growth law at 2008: 95) — as the standard datacenter "
     "unit, with per-core performance deliberately unchanged from "
     "the previous generation: all growth is replication.",
     96),
    ("two-hundred-core", "Two hundred cores", "era-b", 2016, 2021,
     "substrate", False, "projected", ["hundred-core-server"],
     "The socket is a neighbourhood: two hundred engines, one memory "
     "fabric, no hero core.",
     "Mainstream sockets ship about 200 cores (the growth law at "
     "2016: 202) with the flat memory architecture intact — still at "
     "most 1 cache level, the fabric scaled instead of the hierarchy "
     "deepened.",
     202),
    ("four-hundred-core-personal", "Four hundred cores, personal",
     "era-b", 2023, 2026, "substrate", False, "projected",
     ["two-hundred-core"],
     "What actual history calls a server rack, the branch calls a "
     "desk: the personal machine absorbs the datacenter's shape.",
     "Personal machines ship about 400 cores per socket (the growth "
     "law at 2023: 389) at consumer prices — the hardware base Era "
     "I's personal AGI will simply assume.",
     400),
    ("five-hundred-core-continuum", "The 500-core continuum, 2026",
     "era-b", 2026, 2029, "substrate", False, "projected",
     ["four-hundred-core-personal"],
     "The soil of Era I: half a thousand simple cores and instant "
     "storage on every desk — the branch hands the future a machine "
     "worth building an exocortex on.",
     "By 2026 the branch's standard personal machine carries about "
     "500 simple cores (the growth law at 2026: 517; Will's anchor: "
     "about 500 today) on one socket behind the flat memory fabric, "
     "with solid-state storage at memory-adjacent latency — the "
     "configuration the Exocortex era is founded on.",
     500),
    ("thousand-core-socket", "The thousand-core socket", "era-b",
     2033, 2033, "substrate", False, "projected",
     ["five-hundred-core-continuum"],
     "A thousand engines per socket by 2033 — the branch's second "
     "half-century opens where actual history's road never pointed.",
     "A production socket ships 1,000 cores in 2033 (the growth law "
     "at 2033: 997), closing the branch's stated arc: 11 cores in "
     "1985 to 1,000 in 2033 on one geometric law, with no power wall, "
     "no speculation era, and no cache cathedral anywhere on the road.",
     1000),
]

# Additive joins: existing node id -> new prereqs appended (only here
# may a pre-existing node change, and only in its prereqs list).
JOINS = {
    "phext-substrate": ["five-hundred-core-continuum"],
    "personal-agi": ["four-hundred-core-personal"],
    "ranch-compute": ["five-hundred-core-continuum"],
}

COMPUTE_MODEL = {
    "base_cores": 11,
    "base_year": 1985,
    "doubling_years": 7.38,
    "law": "cores(year) = 11 x 2^((year - 1985) / 7.38) — cores per "
           "mainstream socket on the counterfactual branch.",
    "anchors": [
        {"year": 1985, "class": "386-class machine", "cores": 11},
        {"year": 1992, "class": "Pentium-class machine", "cores": 21},
        {"year": 2026, "class": "today's personal machine", "cores": 500},
        {"year": 2033, "class": "the 2033 socket", "cores": 1000},
    ],
    "basis": "Will's anchor numbers are the spec (task "
             "30.10.8/12.10.16/10.11.15, 2026-12-01): about 11 cores "
             "on a 386-class machine, about 21 on a Pentium-class, "
             "about 500 today (2026), 1,000 by 2033. A single "
             "geometric law fits all four anchors within about 5%: "
             "socket core count doubles every 7.38 years from 11 in "
             "1985. That is far slower than the transistor budget's "
             "roughly 2-year doubling, deliberately: on the branch "
             "the budget is spent three ways — replicating simple "
             "cores, building the wide memory fabric and fast "
             "solid-state storage that feed them, and growing "
             "per-core capability — and replication takes the "
             "residual. Because no transistor is ever spent on "
             "speculation machinery or on cache hierarchies hiding "
             "slow storage, the residual is large and steady. "
             "Validator rule R14 checks every core-count node on the "
             "branch against this law within 10% at its start year, "
             "and the anchors themselves against the law within 10%.",
}

NEW_SUBTITLE = (
    "The backstory of The Exocortex of 2130: the whole dependency "
    "path — from controlled fire to the electric century, where the "
    "trunk forks at the 1977 SSD breakthrough and the branch models "
    "the computing industry that should have followed — derived "
    "backwards from the endpoint. Each step is here because what "
    "follows cannot exist without it, or is marked as a branch.")


def make_node(spec):
    (nid, name, era, start, end, domain, spine, grounding, prereqs,
     unlocks, criterion, cores) = spec
    n = {}
    n["coord"] = ""  # recomputed below
    if cores is not None:
        n["cores"] = cores
    n["criterion"] = criterion
    n["domain"] = domain
    n["end"] = end
    n["era"] = era
    n["grounding"] = grounding
    n["id"] = nid
    n["name"] = name
    n["part_of"] = None
    n["prereqs"] = list(prereqs)
    n["progress"] = None
    n["spine"] = spine
    n["start"] = start
    n["unlocks"] = unlocks
    return n


def recompute(tree):
    """The validator's R9/R12 algorithm, copied from check_tree.py so
    the written file is born green; check_tree.py re-derives it all
    independently afterwards."""
    nodes = tree["nodes"]
    by_id = {n["id"]: n for n in nodes}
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
        sink[nid] = 0 if not ds else 1 + max(
            sink_chain(x, stack + (nid,)) for x in ds)
        return sink[nid]

    for nid in by_id:
        dep(nid)
        sink_chain(nid)
    era_index = {e["id"]: i + 1 for i, e in enumerate(tree["eras"])}
    book = {}
    for e in tree["eras"]:
        group = sorted((n for n in nodes if n["era"] == e["id"]
                        and not n.get("part_of")),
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
    for n in nodes:
        r = reach[n["id"]]
        collection = r + 1 if r is not None else 51 + sink[n["id"]]
        n["coord"] = (f"{era_index[n['era']]}.{1 if n['spine'] else 2}."
                      f"{DOMAINS[n['domain']]}/{collection}."
                      f"{n['start'] - 2026}.{book[n.get('part_of') or n['id']]}/"
                      f"{chapter[n['id']]}.{n['end'] - n['start'] + 1}."
                      f"{len(dependents[n['id']]) + 1}")

    def coord_key(n):
        parts = [int(x) for x in n["coord"].replace("/", ".").split(".")]
        lib, shelf, ser, col, vol, bk, ch, sec, scr = parts
        return (col, -vol, -sec, bk, ch, scr, lib, shelf, ser)

    tree["reading_order"] = [n["id"] for n in sorted(nodes, key=coord_key)]


def main():
    path = HERE / "tree.json"
    tree = json.loads(path.read_text())
    before = {n["id"]: copy.deepcopy(n) for n in tree["nodes"]}
    assert len(before) == 232, len(before)

    # eras: append, then set bands to member hulls (computed at end)
    have_eras = {e["id"] for e in tree["eras"]}
    for e in NEW_ERAS:
        assert e["id"] not in have_eras
        tree["eras"].append({"blurb": e["blurb"], "end": 0, "id": e["id"],
                             "name": e["name"], "start": 0,
                             "window": e["window"]})

    new_nodes = [make_node(s) for s in TRUNK]
    new_nodes.append(make_node(BRANCH_POINT))
    new_nodes += [make_node(s) for s in BRANCH]
    have = set(before)
    for n in new_nodes:
        assert n["id"] not in have, n["id"]
        tree["nodes"].append(n)

    by_id = {n["id"]: n for n in tree["nodes"]}
    for nid, extra in JOINS.items():
        for p in extra:
            assert p in by_id and p not in by_id[nid]["prereqs"]
            by_id[nid]["prereqs"].append(p)

    # era bands = hulls of members (R6)
    for e in tree["eras"]:
        mem = [n for n in tree["nodes"] if n["era"] == e["id"]]
        e["start"] = min(n["start"] for n in mem)
        e["end"] = max(n["end"] for n in mem)

    tree["compute_model"] = COMPUTE_MODEL
    tree["subtitle"] = NEW_SUBTITLE
    # top-level key order: alphabetical, as the file has always been
    tree = {k: tree[k] for k in sorted(tree)}

    recompute(tree)

    # ---- discipline assertions
    after = {n["id"]: n for n in tree["nodes"]}
    for nid, old in before.items():
        new = after[nid]
        assert new["coord"] == old["coord"], \
            f"existing coord moved: {nid} {old['coord']} -> {new['coord']}"
        strip = lambda n: {k: v for k, v in n.items() if k != "prereqs"}
        assert strip(new) == strip(old), f"existing node changed: {nid}"
        if nid in JOINS:
            assert new["prereqs"] == old["prereqs"] + JOINS[nid], nid
        else:
            assert new["prereqs"] == old["prereqs"], \
                f"existing prereqs changed: {nid}"

    out = json.dumps(tree, indent=1, ensure_ascii=False) + "\n"
    path.write_text(out)
    sha = hashlib.sha256(out.encode()).hexdigest()
    print(f"tree.json: {len(tree['nodes'])} nodes "
          f"({len(TRUNK)} trunk, 1 branch point, {len(BRANCH)} branch), "
          f"{len(tree['eras'])} eras, sha256 {sha}")
    for e in tree["eras"]:
        mem = [n for n in tree["nodes"] if n["era"] == e["id"]]
        print(f"  {e['id']:8s} band {e['start']}..{e['end']}  "
              f"{len(mem)} nodes")
    print("joins:", {k: v for k, v in JOINS.items()})


if __name__ == "__main__":
    main()
