#!/usr/bin/env python3
"""Build a BCS preliminary mock test in the official section marks, from real questions or as a blueprint for new ones.

Examples
  python3 scripts/mock_test.py                          # 200 real previous questions, current marks, answer key
  python3 scripts/mock_test.py --n 50 --seed 7          # a 50-question mini mock in the same proportions
  python3 scripts/mock_test.py --blueprint --n 200      # plan for writing 200 NEW questions: section, subtopic and
                                                        # real model questions for each slot
  python3 scripts/mock_test.py --section math,mental --n 30
  python3 scripts/mock_test.py --old-marks              # 35th-49th BCS marks instead of the current ones
Marking: +1 for a right answer, -0.50 for a wrong one, 0 if left blank. 200 marks take 2 hours.
"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import qbank  # noqa: E402


def scale(weights, total, rng=None):
    """Split total over weights: whole shares first, then the leftover slots. Without rng the leftovers go to the
    largest remainders; with rng they are drawn at random in proportion to the remainders, so seeds vary coverage."""
    s = sum(weights.values())
    raw = {k: v * total / s for k, v in weights.items()}
    out = {k: int(v) for k, v in raw.items()}
    left = total - sum(out.values())
    rest = {k: raw[k] - out[k] for k in raw if raw[k] - out[k] > 0}
    if rng is None:
        for k in sorted(rest, key=rest.get, reverse=True)[:left]:
            out[k] += 1
    else:
        for _ in range(left):
            k = rng.choices(list(rest), weights=list(rest.values()))[0]
            out[k] += 1
            rest.pop(k)
    return {k: v for k, v in out.items() if v}


def main():
    ap = qbank.parser(__doc__.splitlines()[0])
    ap.add_argument("--n", type=int, default=200, help="number of questions (default 200, a full preliminary)")
    ap.add_argument("--old-marks", action="store_true", help="use the 35th-49th BCS marks")
    ap.add_argument("--blueprint", action="store_true",
                    help="print a plan for NEW questions instead of a paper of real ones")
    ap.add_argument("--examples", type=int, default=2, help="blueprint: real model questions per slot group")
    ap.add_argument("--title", default="BCS Preliminary Mock Test")
    ap.add_argument("--seed", type=int)
    args = ap.parse_args()
    if not args.bcs:
        args.bcs = "35-50"
    if args.kind == "any":
        args.kind = "general"
    args.clean = True

    secs = [s.strip() for s in args.section.split(",")] if args.section else list(qbank.SECTIONS)
    weights = {s: qbank.SECTIONS[s][2 if args.old_marks else 1] for s in secs}
    quota = scale(weights, args.n)   # section counts follow the marks; at small n a 20-mark section can round down
    pool = qbank.select(_no_section(args))
    by_sec = collections.defaultdict(list)
    for q in pool:
        by_sec[q["section"]].append(q)

    minutes = round(args.n * 120 / 200)
    print(f"# {args.title}\n")
    print(f"{args.n} MCQ · {args.n} marks · {minutes} minutes · +1 right, −0.50 wrong, 0 blank · "
          f"marks plan: {'35th–49th BCS' if args.old_marks else 'from the 50th BCS'}\n")
    print("Sections: " + ", ".join(f"{qbank.SECTIONS[s][0]} {n}" for s, n in quota.items()) + "\n")

    if args.blueprint:
        return blueprint(quota, by_sec, args)

    picked = []
    for s, n in quota.items():
        subs = collections.Counter(q["topic"] for q in by_sec[s])
        plan = scale(subs, n, random.Random(args.seed))
        for sub, k in plan.items():
            picked += qbank.sample([q for q in by_sec[s] if q["topic"] == sub], k, args.seed)
    n = 0
    for s in quota:
        print(f"## {qbank.SECTIONS[s][0]}\n")
        for q in [q for q in picked if q["section"] == s]:
            n += 1
            q["_n"] = n
            print(f"**{n}.** {q['q'].strip()}\n")
            for i, o in enumerate(q["o"]):
                print(f"- ({qbank.LETTERS[i]}) {o}")
            print()
    print("---\n\n## Answer key\n")
    print("| # | Answer | Section / subtopic | Asked in |\n|---|---|---|---|")
    for q in sorted(picked, key=lambda q: q["_n"]):
        asked = "; ".join(e["n"] for e in q["ex"])
        print(f"| {q['_n']} | {qbank.right(q).replace('|', '/')} | {q['section']} / {q['sub']} | {asked} |")
    return 0


def blueprint(quota, by_sec, args):
    print("Blueprint for NEW questions (a working plan for you, not for the user: do not paste it). Write one new "
          "question per slot in the style of its model questions (references/question-writing.md), and put the right "
          "answer at the letter given, so the key is balanced. Model questions are real and shown as printed, misprints "
          "included; do not copy or reword them, and do not copy their misprints.\n")
    rng = random.Random(args.seed)
    total = sum(quota.values())
    letters = [qbank.LETTERS[i % 4] for i in range(total)]
    rng.shuffle(letters)
    slot = 0
    for s, n in quota.items():
        subs = collections.Counter(q["topic"] for q in by_sec[s] if any(e["bcs"] >= 43 for e in q["ex"]))
        subs = subs or collections.Counter(q["topic"] for q in by_sec[s])
        plan = scale(subs, n, rng)
        print(f"## {qbank.SECTIONS[s][0]} (`{s}`) — {n} question{'s' if n > 1 else ''}\n")
        for sub, k in sorted(plan.items(), key=lambda x: -x[1]):
            slots = range(slot + 1, slot + k + 1)
            span = f"Slot {slot + 1}" if k == 1 else f"Slots {slot + 1}–{slot + k}"
            keys = ", ".join(f"{i}→{letters[i - 1]}" for i in slots)
            print(f"### {span}: {sub} (right answer at {keys})\n")
            slot += k
            models = qbank.sample([q for q in by_sec[s] if q["topic"] == sub], args.examples, args.seed)
            for q in models:
                opts = " / ".join(q["o"])
                print(f"- model: {' '.join(q['q'].split())} — {opts} → {qbank.right(q)} "
                      f"[{'; '.join(e['n'] for e in q['ex'])}]")
            print()
    return 0


def _no_section(args):
    import copy
    a = copy.copy(args)
    a.section = None
    return a


if __name__ == "__main__":
    sys.exit(main())
