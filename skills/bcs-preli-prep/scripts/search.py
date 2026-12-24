#!/usr/bin/env python3
"""Find previous BCS preliminary questions, exactly as printed, with answer and the papers they came from.

--text matches plain substrings, case-insensitive, in the question, the options and (unless --question-only) the
bank's explanation; all words must appear. Bangla spellings vary (গ্রেফতার/গ্রেপ্তার, ী/ি), so try variants.

Examples
  python3 scripts/search.py --section bangladesh --sub সংবিধান --bcs 43-50
  python3 scripts/search.py --text "পদ্মা সেতু" --explain
  python3 scripts/search.py --section english --sub Preposition --random 10 --no-answers
  python3 scripts/search.py --repeated --section international --limit 30
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import qbank  # noqa: E402


def main():
    ap = qbank.parser(__doc__.splitlines()[0])
    ap.add_argument("--limit", type=int, default=20, help="how many to show (0 = all)")
    ap.add_argument("--random", type=int, metavar="N", help="show N random matches instead of the newest first")
    ap.add_argument("--seed", type=int)
    ap.add_argument("--no-answers", action="store_true", help="hide answers, for self-testing")
    ap.add_argument("--explain", action="store_true", help="also print the bank's explanation")
    ap.add_argument("--json", action="store_true", help="print raw records as JSON lines (one JSON object per line)")
    ap.add_argument("--all-records", action="store_true",
                    help="show every record; by default a question printed in several BCS is shown once")
    args = ap.parse_args()

    qs = qbank.select(args)
    if not args.all_records:
        qs = qbank.merge_repeats(qs)
    if args.random:
        qs = qbank.sample(qs, args.random, args.seed)
    else:
        qs.sort(key=lambda q: (-len(q.get("seen_in", [])), -max(e["bcs"] for e in q["ex"])))
        if args.limit:
            qs = qs[:args.limit]
    total = None if args.random else len(qbank.merge_repeats(qbank.select(args)) if not args.all_records
                                             else qbank.select(args))
    if args.json:
        for q in qs:
            print(json.dumps(q, ensure_ascii=False))
        return 0
    print(f"## {len(qs)} shown" + (f" of {total} found" if total is not None else "") + "\n")
    for i, q in enumerate(qs, 1):
        print(qbank.mcq_md(q, i, answer=not args.no_answers, explanation=args.explain) + "\n")
    if args.no_answers and qs:
        print("### Answers\n")
        print(", ".join(f"{i}. {qbank.right(q)}" for i, q in enumerate(qs, 1)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
