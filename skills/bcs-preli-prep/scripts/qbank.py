"""Shared loader and filters for the BCS question bank in ../data (Python 3 standard library only)."""
import argparse, json, random, re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
LETTERS = "abcde"
BN_LETTERS = "কখগঘঙ"
# section key: (Bangla name, marks from the 50th BCS, marks 35th-49th BCS)
SECTIONS = {
    "bangla": ("বাংলা ভাষা ও সাহিত্য", 30, 35),
    "english": ("ইংরেজি ভাষা ও সাহিত্য", 30, 35),
    "bangladesh": ("বাংলাদেশ বিষয়াবলি", 25, 30),
    "international": ("আন্তর্জাতিক বিষয়াবলি", 25, 20),
    "geography": ("ভূগোল, পরিবেশ ও দুর্যোগ ব্যবস্থাপনা", 10, 10),
    "science": ("সাধারণ বিজ্ঞান", 15, 15),
    "computer": ("কম্পিউটার ও তথ্যপ্রযুক্তি", 15, 15),
    "math": ("গাণিতিক যুক্তি", 20, 15),
    "mental": ("মানসিক দক্ষতা", 15, 15),
    "ethics": ("নৈতিকতা, মূল্যবোধ ও সুশাসন", 15, 10),
}


def _read(stem):
    """data/<stem>.json, or the Gemini zip's data/<stem>.txt / data/<stem>-01.txt, -02.txt ... parts (JSON arrays)."""
    for f in (DATA / f"{stem}.json", DATA / f"{stem}.txt"):
        if f.exists():
            return json.loads(f.read_text(encoding="utf-8"))
    parts = sorted(DATA.glob(f"{stem}-[0-9][0-9].txt"))
    if not parts:
        raise FileNotFoundError(f"no {stem}.json, {stem}.txt or {stem}-NN.txt in {DATA}")
    return [r for p in parts for r in json.loads(p.read_text(encoding="utf-8"))]


def load():
    """The MCQs. The Gemini package stores them slimmer (no `expl`, `file`, redundant `at` or `sub`, and `ex` as
    paper names only) to fit Gemini's upload size; this puts the missing fields back."""
    qs = _read("mcq")
    papers = None
    for q in qs:
        q.setdefault("sub", q["topic"])
        if q.get("at") is None and q.get("a") is not None:
            q["at"] = q["o"][q["a"]]
        if q["ex"] and isinstance(q["ex"][0], str):
            if papers is None:
                papers = {e["name"]: {"n": e["name"], "bcs": e["bcs"], "date": e.get("date"), "kind": e["kind"]}
                          for e in exams()}
            q["ex"] = [dict(papers[n]) for n in q["ex"]]
    return qs


def exams():
    return _read("exams")


def add_filters(ap):
    ap.add_argument("--section", help="section key(s), comma separated: " + ", ".join(SECTIONS))
    ap.add_argument("--subject", help="subject file key(s), e.g. bangla-sahitya, english-literature (references/syllabus.md)")
    ap.add_argument("--sub", help="text inside the subtopic or topic name, e.g. 'সংবিধান', 'Preposition', 'ব্যাকরণ'")
    ap.add_argument("--text", help="words that must all appear in the question, its options or its explanation")
    ap.add_argument("--bcs", help="BCS number or range, e.g. 47 or 35-50")
    ap.add_argument("--kind", choices=["general", "special", "any"], default="any",
                    help="general = full preliminary papers; special = special BCS papers")
    ap.add_argument("--repeated", action="store_true", help="only questions asked in more than one BCS")
    ap.add_argument("--question-only", action="store_true",
                    help="--text searches only the question and options, not the bank's explanation")
    ap.add_argument("--clean", action="store_true",
                    help="leave out records with data warnings (missing figure or passage, cancelled, no right option)")


def _range(spec):
    if not spec:
        return None
    a, _, b = spec.partition("-")
    return int(a), int(b or a)


def exam_ok(e, args):
    r = _range(args.bcs)
    if r and not r[0] <= e["bcs"] <= r[1]:
        return False
    if args.kind != "any" and e["kind"] != args.kind:
        return False
    return True


def _loose(text):
    return re.sub(r"[\s,]+", " ", text.lower()).strip()


def matches(q, args):
    if args.section and q["section"] not in {s.strip() for s in args.section.split(",")}:
        return False
    if args.subject and q["subject"] not in {s.strip() for s in args.subject.split(",")}:
        return False
    if args.sub and not any(_loose(args.sub) in _loose(q.get(k, "")) for k in ("sub", "topic")):
        return False
    if args.text:
        hay = (q["q"] + " " + " ".join(q["o"]) + ("" if args.question_only else " " + q.get("expl", ""))).lower()
        if not all(w in hay for w in args.text.lower().split()):
            return False
    if (args.bcs or args.kind != "any") and not any(exam_ok(e, args) for e in q["ex"]):
        return False
    if args.repeated and not q.get("seen_in"):
        return False
    if args.clean and q.get("issues"):
        return False
    return True


def select(args):
    return [q for q in load() if matches(q, args)]


def merge_repeats(qs):
    """One record per question that was printed in several BCS, with the papers of all its copies."""
    out, seen = [], {}
    for q in qs:
        key = (re.sub(r"\s+", "", q["q"]), right(q))
        if q.get("seen_in") and key in seen:
            first = seen[key]
            first["ex"] = first["ex"] + [e for e in q["ex"] if e not in first["ex"]]
            continue
        q = dict(q)
        seen[key] = q
        out.append(q)
    return out


def sample(items, n, seed=None):
    items = items[:]
    random.Random(seed).shuffle(items)
    return items[:n] if n else items


def right(q):
    a = q.get("a")
    return f"({LETTERS[a]}) {q['o'][a]}" if a is not None else (q.get("at") or "not given")


def asked(q):
    names = [f"{e['n']} ({e['date']})" if e.get("date") else e["n"] for e in q["ex"]]
    out = "Asked in: " + "; ".join(names)
    others = [b for b in q.get("seen_in", []) if b not in {e["bcs"] for e in q["ex"]}]
    if others:
        out += " · same question also in BCS " + ", ".join(map(str, others))
    return out


def mcq_md(q, n, answer=True, explanation=False):
    out = [f"**{n}.** {q['q'].strip()}", ""]
    out += [f"- ({LETTERS[i]}) {o}" for i, o in enumerate(q["o"])]
    if answer:
        out += ["", f"Answer: **{right(q)}**"]
        if explanation and q.get("expl"):
            out += ["", "Explanation (from the bank): " + " ".join(q["expl"].split())]
    if q.get("issues"):
        out.append(f"Data warning: {', '.join(q['issues'])} (see SKILL.md, 'Damaged records').")
    out.append(f"<sub>{asked(q)} · {SECTIONS[q['section']][0]} / {q['sub']} · id {q['id']}</sub>")
    return "\n".join(out)


def parser(desc):
    ap = argparse.ArgumentParser(description=desc)
    add_filters(ap)
    return ap
