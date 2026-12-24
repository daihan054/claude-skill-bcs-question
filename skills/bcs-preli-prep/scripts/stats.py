#!/usr/bin/env python3
"""Measure the BCS question pattern of any slice of the bank: sections, subtopics, trend, repeats.

Examples
  python3 scripts/stats.py --bcs 43-50 --kind general                # recent general papers
  python3 scripts/stats.py --section international --compare          # 35th-42nd against 43rd-50th
  python3 scripts/stats.py --bcs 47                                   # one paper
  python3 scripts/stats.py --list-exams
"""
import collections, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import qbank  # noqa: E402


def share(qs, key):
    c = collections.Counter(key(q) for q in qs)
    return c, max(1, len(qs))


def main():
    ap = qbank.parser(__doc__.splitlines()[0])
    ap.add_argument("--top", type=int, default=12, help="how many subtopics and repeats to list")
    ap.add_argument("--compare", action="store_true",
                    help="compare general papers of the 35th-42nd BCS with the 43rd-50th BCS for this slice")
    ap.add_argument("--eras", default="35-42,43-50", help="with --compare: two BCS ranges, e.g. 13-34,43-50")
    ap.add_argument("--list-exams", action="store_true", help="list the papers in the bank")
    args = ap.parse_args()

    if args.list_exams:
        for e in qbank.exams():
            if args.bcs and not qbank.exam_ok({"bcs": e["bcs"], "kind": e["kind"]}, args):
                continue
            sec = ", ".join(f"{k} {n}" for k, n in e["sections"].items())
            print(f"- {e['name']} ({e['date']}) · {e['kind']} · {e['questions']} Q · {sec}")
        return 0

    if args.compare:
        args.kind = "general"
        (a_lo, a_hi), (b_lo, b_hi) = [tuple(map(int, e.split("-"))) for e in args.eras.split(",")]
        old, new = qbank.select(_with(args, f"{a_lo}-{a_hi}")), qbank.select(_with(args, f"{b_lo}-{b_hi}"))
        o = lambda n: f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
        print(f"# {o(a_lo)}–{o(a_hi)} BCS ({len(old)} Q) against {o(b_lo)}–{o(b_hi)} BCS ({len(new)} Q), general papers\n")
        print("Shares are of all questions in this slice in each era; pp = percentage points. Bangla uses era-stable"
              " topic groups.\n")
        blocks = [("Topic", lambda q: f"{q['topic']} ({q['section']})")]
        if len({q["section"] for q in old + new}) > 1:
            blocks.insert(0, ("Section", lambda q: q["section"]))
        for name, key in blocks:
            co, no = share(old, key)
            cn, nn = share(new, key)
            rows = sorted(set(co) | set(cn), key=lambda k: -(cn[k] / nn - co[k] / no))
            print(f"## {name}: newer share minus older share\n")
            show = rows if len(rows) <= 2 * args.top else rows[:args.top] + ["…"] + rows[-args.top:]
            for k in show:
                if k == "…":
                    print("- …")
                    continue
                print(f"- {k}: {co[k]} → {cn[k]} ({co[k] / no:.1%} → {cn[k] / nn:.1%}, {(cn[k] / nn - co[k] / no) * 100:+.1f} pp)")
            print()
        return 0

    qs = qbank.select(args)
    papers = collections.Counter(e["n"] for q in qs for e in q["ex"] if qbank.exam_ok(e, args))
    print(f"# {len(qs)} questions from {len(papers)} paper{'s' if len(papers) != 1 else ''}\n")
    if not qs:
        return 0
    c, n = share(qs, lambda q: q["section"])
    print("## Sections\n")
    for k, v in c.most_common():
        print(f"- {qbank.SECTIONS[k][0]} ({k}): {v} · {v / n:.1%}")
    subs = collections.Counter((q["section"], q["topic"]) for q in qs)
    print(f"\n## Top {args.top} topics\n")
    for (s, sub), v in subs.most_common(args.top):
        print(f"- {sub} ({s}) — {v}")
    rep = sorted((q for q in qs if q.get("seen_in")), key=lambda q: -len(q["seen_in"]))[:args.top]
    if rep:
        print("\n## Asked in more than one BCS\n")
        seen = set()
        for q in rep:
            if q["q"] in seen:
                continue
            seen.add(q["q"])
            print(f"- [BCS {', '.join(map(str, q['seen_in']))}] {' '.join(q['q'].split())[:220]} → {qbank.right(q)}")
    print("\n(Same idea in other words is a separate record; add related records up yourself before calling a topic"
          " 'repeated'.)")
    return 0


def _with(args, bcs):
    import copy
    a = copy.copy(args)
    a.bcs = bcs
    return a


if __name__ == "__main__":
    sys.exit(main())
