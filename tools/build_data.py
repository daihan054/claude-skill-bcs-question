#!/usr/bin/env python3
"""Build the skill's data and measured references from the BCS question bank repo.

    python3 tools/build_data.py --repo "../BCS-question-bank"

Writes into skills/bcs-preli-prep/:
  data/mcq.json                   JSON array, one MCQ per line
  data/exams.json                 every BCS paper: number, date, kind, question count, section and subject mix
  references/exam-patterns.md     measured patterns: section share by era, rising and falling subtopics, repeats
  references/syllabus.md          subject -> subtopic counts, recent and all time
  SKILL.md                        only the text between the PATTERN markers: the one-page pattern summary
Run it again whenever the question bank gets new papers, then run tools/package.py.
"""
import argparse, collections, hashlib, json, re, unicodedata
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent.parent
SKILL = HERE / "skills" / "bcs-preli-prep"
REPO_URL = "https://github.com/daihan054/BCS-question-bank/blob/main/"
MCQ_DIR = "1. All-previous-year-answer/mcq-answers"

# BPSC preliminary sections. Marks: from the 50th BCS on, and the scheme used from the 35th to the 49th BCS.
SECTIONS = [
    # key, Bangla name, English name, subject files, marks now, marks 35th-49th
    ("bangla", "বাংলা ভাষা ও সাহিত্য", "Bangla language & literature", ["bangla-bhasha", "bangla-sahitya"], 30, 35),
    ("english", "ইংরেজি ভাষা ও সাহিত্য", "English language & literature", ["english-language", "english-literature"], 30, 35),
    ("bangladesh", "বাংলাদেশ বিষয়াবলি", "Bangladesh affairs", ["bangladesh-affairs"], 25, 30),
    ("international", "আন্তর্জাতিক বিষয়াবলি", "International affairs", ["international-affairs"], 25, 20),
    ("geography", "ভূগোল, পরিবেশ ও দুর্যোগ ব্যবস্থাপনা", "Geography, environment & disaster management", ["geography-environment"], 10, 10),
    ("science", "সাধারণ বিজ্ঞান", "General science", ["general-science"], 15, 15),
    ("computer", "কম্পিউটার ও তথ্যপ্রযুক্তি", "Computer & ICT", ["computer-ict"], 15, 15),
    ("math", "গাণিতিক যুক্তি", "Mathematical reasoning", ["math"], 20, 15),
    ("mental", "মানসিক দক্ষতা", "Mental ability", ["mental-ability"], 15, 15),
    ("ethics", "নৈতিকতা, মূল্যবোধ ও সুশাসন", "Ethics, values & good governance", ["ethics-governance"], 15, 10),
]
SECTION_OF = {f: s[0] for s in SECTIONS for f in s[3]}
ERAS = [("10th–34th BCS (1989–2013, mostly 100 marks)", 0, 34), ("35th–42nd BCS (2015–2021)", 35, 42),
        ("43rd–50th BCS (2021–2026)", 43, 50)]
RECENT = (35, 50)

BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")
Q_START = re.compile(r"^(\d+)\.\s+\*\*")
OPTION = re.compile(r"^\s*\(([a-e])\)\s?(.*?)\s*$")
ANSWER = re.compile(r"^\s*answer:\s*(.*?)\s*$")
TAGS = re.compile(r"\*(\[[^*]*\])\*\s*$")


def norm(text):
    """Compare text while ignoring spacing, case, digit script and quote marks; maths symbols still count."""
    text = unicodedata.normalize("NFC", text).translate(BN_DIGITS).lower()
    return re.sub(r"[\s‘’“”'\"`*_]+", "", text).replace("–", "-").replace("−", "-")


def parse_tag(tag):
    out = []
    for part in re.findall(r"\[([^\]]+)\]", tag):
        m = re.match(r"(.+?)\s+(\d{4}-\d{2}-\d{2})$", part.strip())
        name, date = (m.group(1), m.group(2)) if m else (part.strip(), "")
        b = re.match(r"(\d+)(st|nd|rd|th)\s+BCS", name)
        if b:
            out.append({"n": name, "bcs": int(b.group(1)), "date": date})
    return out


def blocks(lines):
    """Yield (subtopic, question lines) for every question of one subject file."""
    sub, cur = "", None
    for line in lines:
        if line.startswith("## "):
            if cur:
                yield sub, cur
                cur = None
            sub = re.sub(r"\s*\(\d+\)\s*$", "", line[3:]).strip()
            continue
        if Q_START.match(line):
            if cur:
                yield sub, cur
            cur = [line]
        elif cur is not None:
            cur.append(line)
    if cur:
        yield sub, cur


def parse_question(lines):
    stem, opts, ans, expl, mode = [], [], None, [], "stem"
    for line in lines:
        if mode == "stem":
            if OPTION.match(line):
                mode = "opts"
            else:
                stem.append(line)
                continue
        if mode == "opts":
            m = OPTION.match(line)
            if m:
                opts.append((m.group(1), m.group(2)))
                continue
            a = ANSWER.match(line)
            if a:
                ans = a.group(1)
                mode = "after"
                continue
            if line.strip() and opts and not line.strip().startswith("<"):
                opts[-1] = (opts[-1][0], opts[-1][1] + " " + line.strip())
            continue
        if "<blockquote>" in line:
            mode = "expl"
            continue
        if mode == "expl":
            if "</blockquote>" in line:
                mode = "done"
                continue
            expl.append(line.strip())
    head = "\n".join(l.rstrip() for l in stem).strip()
    head = Q_START.sub("**", head, count=1)
    tag = TAGS.search(head)
    exams = parse_tag(tag.group(1)) if tag else []
    if tag:
        head = head[:tag.start()].rstrip()
    if head.startswith("**") and head.endswith("**"):
        head = head[2:-2]
    return head.strip(), opts, ans, "\n".join(expl).strip(), exams


def exam_kinds(repo):
    """Kind of each paper (general / special / cancelled) from the bank's progress table."""
    kinds = {}
    path = repo / MCQ_DIR / "suggestion" / "mcq-question-count.md"
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*(\d+(?:st|nd|rd|th) BCS(?: \([^)]*\))?)\s*\((\d{4}-\d{2}-\d{2})\)\s*\|\s*(.*)\|", line)
        if not m:
            continue
        status = m.group(3)
        kind = "cancelled" if "Cancelled" in m.group(1) else "special" if re.search(r"স্পেশাল|Special", status) else "general"
        kinds[m.group(1)] = (kind, re.sub(r"^✅\s*সম্পূর্ণ\s*—\s*", "", status).strip())
    return kinds


# The bank's Bangla files use broad subtopics for older papers and finer ones for newer papers. For trends, these
# era-stable groups ("topic") put both under one name. Every other subject keeps its subtopic as its topic.
BANGLA_TOPICS = {
    "ব্যাকরণ (ধ্বনি, পদ, কারক, সন্ধি, সমাস, বাক্য)": ["ব্যাকরণ ও ভাষা", "পদ, কারক ও প্রকরণ", "ধ্বনি ও বর্ণ", "বাক্য",
                                                   "সমাস", "সন্ধি", "ভাষা ও অভিধান"],
    "শব্দ, বানান, অর্থ ও বাগধারা": ["শব্দ-বানান-অর্থ", "শব্দ ও অর্থ", "শব্দ, বানান ও অর্থ", "বানান শুদ্ধি", "বাগধারা"],
    "প্রাচীন ও মধ্যযুগের সাহিত্য": ["প্রাচীন ও মধ্যযুগ", "প্রাচীন ও মধ্যযুগের সাহিত্য", "লোকসাহিত্য"],
    "আধুনিক সাহিত্য: কবি, লেখক ও রচনা": ["কবি-লেখক-রচনা", "কবি, লেখক ও রচনা", "কবি-সাহিত্যিক পরিচিতি", "কবিতা",
                                        "নাটক", "উপন্যাস", "উপন্যাস ও কথাসাহিত্য", "ছন্দ ও অলংকার"],
    "পত্রিকা ও সাহিত্য সংগঠন": ["পত্রিকা ও সংস্কৃতি", "পত্রিকা ও সাহিত্য সংগঠন"],
}
TOPIC_OF = {sub: t for t, subs in BANGLA_TOPICS.items() for sub in subs}


def canon_subs(recs):
    """One spelling per subtopic: names that differ only by commas or spaces take the spelling of the newest papers."""
    key = lambda s: re.sub(r"[\s,،]+", "", s)
    best = {}
    for r in sorted(recs, key=lambda r: max(e["bcs"] for e in r["ex"]) if r["ex"] else 0):
        best[(r["subject"], key(r["sub"]))] = r["sub"]
    for r in recs:
        r["sub"] = best[(r["subject"], key(r["sub"]))]
        r["topic"] = TOPIC_OF.get(r["sub"], r["sub"]) if r["section"] == "bangla" else r["sub"]
    unknown = {r["sub"] for r in recs if r["section"] == "bangla" and r["sub"] not in TOPIC_OF}
    if unknown:
        print("Bangla subtopics without a topic group (add them to BANGLA_TOPICS):", ", ".join(sorted(unknown)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True, help="path of the BCS-question-bank repo")
    repo = Path(ap.parse_args().repo).resolve()
    kinds = exam_kinds(repo)
    recs, problems = [], collections.Counter()
    for path in sorted((repo / MCQ_DIR).glob("*.md")):
        subject = path.stem
        if subject not in SECTION_OF:
            continue
        for sub, lines in blocks(path.read_text(encoding="utf-8").splitlines()):
            q, opts, ans, expl, exams = parse_question(lines)
            letters = [l for l, _ in opts]
            o = [t.strip() for _, t in opts]
            issues = []
            a = None
            m = re.match(r"([a-e])\b\s*[—–-]?\s*(.*)$", ans or "")
            if m and m.group(1) in letters:
                a = letters.index(m.group(1))
                at = m.group(2).strip()
            else:
                at = (ans or "").strip()
                issues.append("cancelled-by-bpsc" if re.match(r"বাতিল", at) else "no-correct-option")
            if len(o) < 2:
                issues.append("no-options")
            elif len({re.sub(r"\s+", "", x) for x in o}) < len(o) and not all(re.fullmatch(r"চিত্র \(.\)", x) for x in o):
                issues.append("duplicate-options")
            if re.search(r"চিত্রভিত্তিক|চিত্রনির্ভর|চিত্র আকারে|ছবি আকারে|নিচের চিত্রে|চিত্রে প্রদর্শিত|চিত্র অনুসারে|"
                         r"প্রদত্ত চিত্র|চিত্র/", q) or "চিত্র ছাড়া" in expl or (
                             o and all(re.fullmatch(r"চিত্র \(.\)", x) for x in o)):
                issues.append("figure-missing")
            if q.startswith("[Passage"):
                issues.append("passage-not-included")
            if not exams:
                problems["no exam tag"] += 1
            for e in exams:
                k = kinds.get(e["n"]) or kinds.get(re.sub(r"\s*\(.*\)$", "", e["n"]))
                e["kind"] = ("special" if "Special" in e["n"] else "cancelled" if "Cancelled" in e["n"]
                             else k[0] if k else "general")
            rid = hashlib.sha1(f"{subject}|{norm(q)}|{'|'.join(map(norm, o))}".encode()).hexdigest()[:12]
            rec = {"id": rid, "section": SECTION_OF[subject], "subject": subject, "sub": sub, "q": q, "o": o, "a": a,
                   "at": at, "ex": exams, "expl": expl,
                   "file": REPO_URL + quote(f"{MCQ_DIR}/{subject}.md")}
            if issues:
                rec["issues"] = issues
            recs.append(rec)
    canon_subs(recs)
    # the same question asked in more than one BCS (matched by question text and right answer)
    groups = collections.defaultdict(list)
    for r in recs:
        if "figure-missing" in r.get("issues", []) or len(norm(r["q"])) < 8:
            continue
        right = r["o"][r["a"]] if r["a"] is not None else r["at"]
        groups[norm(r["q"]) + "|" + norm(right)].append(r)
    for g in groups.values():
        seen = sorted({e["bcs"] for r in g for e in r["ex"]})
        if len(seen) > 1:
            for r in g:
                r["seen_in"] = seen
    data = SKILL / "data"
    data.mkdir(parents=True, exist_ok=True)
    (data / "mcq.json").write_text("[\n" + ",\n".join(json.dumps(r, ensure_ascii=False) for r in recs) + "\n]\n",
                                   encoding="utf-8")
    exams = write_exams(recs, kinds, data)
    write_syllabus(recs)
    write_patterns(recs, exams)
    write_brief(recs)
    print(f"{len(recs)} MCQ, {len(exams)} papers -> {SKILL}" + (f"; problems: {dict(problems)}" if problems else ""))


def write_exams(recs, kinds, data):
    ex = {}
    for r in recs:
        for e in r["ex"]:
            d = ex.setdefault(e["n"], {"name": e["n"], "bcs": e["bcs"], "date": e["date"], "kind": e["kind"],
                                       "note": (kinds.get(e["n"]) or kinds.get(re.sub(r"\s*\(.*\)$", "", e["n"]))
                                                or ("", ""))[1], "questions": 0,
                                       "sections": collections.Counter(), "subjects": collections.Counter()})
            d["questions"] += 1
            d["sections"][r["section"]] += 1
            d["subjects"][r["subject"]] += 1
    out = sorted(ex.values(), key=lambda d: (d["bcs"], d["date"]), reverse=True)
    for d in out:
        d["sections"] = {s[0]: d["sections"][s[0]] for s in SECTIONS if d["sections"][s[0]]}
        d["subjects"] = dict(d["subjects"].most_common())
    (data / "exams.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def table(rows, head):
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return out + [""]


def bcs_of(r):
    return [e["bcs"] for e in r["ex"]]


def in_range(r, lo, hi, general_only=False):
    return any(lo <= e["bcs"] <= hi and (not general_only or e["kind"] == "general") for e in r["ex"])


def write_syllabus(recs):
    out = ["# Syllabus map: section → subject → subtopic", "",
           "Counts of questions in the bank. *Recent* = 35th–50th BCS. Keys in `code` are what the scripts take",
           "(`--section`, `--subject`; `--sub` matches any part of a subtopic name).", ""]
    for key, bn, en, files, now, _ in SECTIONS:
        out += [f"## {bn} / {en} (`{key}`, {now} marks)", ""]
        for f in files:
            rs = [r for r in recs if r["subject"] == f]
            subs = collections.Counter(r["sub"] for r in rs)
            rec = collections.Counter(r["sub"] for r in rs if in_range(r, *RECENT))
            out += [f"### `{f}` — {len(rs)} questions", ""]
            out += table([(s, n, rec[s]) for s, n in subs.most_common()], ["Subtopic", "All", "Recent"])
    (SKILL / "references").mkdir(parents=True, exist_ok=True)
    (SKILL / "references" / "syllabus.md").write_text("\n".join(out), encoding="utf-8")


def write_patterns(recs, exams):
    sec_name = {s[0]: s[1] for s in SECTIONS}
    out = ["# BCS preliminary: measured question patterns", "",
           "Built by `tools/build_data.py` from the question bank. Every number below is a count of real questions.",
           "The bank files each question under one subject, which can differ a little from the section BPSC printed it",
           "in, so per-section counts of one paper can be off by one or two from the official marks.", "",
           "## Contents", "", "1. Mark distribution", "2. Papers in the bank", "3. Section share by era",
           "4. Section counts in each recent general paper", "5. Rising and falling subtopics",
           "6. Most-asked subtopics in recent papers", "7. Questions asked in more than one BCS", ""]
    out += ["## 1. Mark distribution (200 marks, 2 hours, −0.50 for each wrong answer)", "",
            "BPSC changed the preliminary marks from the 50th BCS. Use the current column for a mock test.", ""]
    out += table([(f"{bn} (`{k}`)", now, old) for k, bn, _, _, now, old in SECTIONS] + [("**Total**", 200, 200)],
                 ["Section", "From 50th BCS", "35th–49th BCS"])
    out += ["## 2. Papers in the bank", ""]
    out += table([(e["name"], e["date"], e["kind"], e["questions"]) for e in exams],
                 ["Paper", "Date", "Kind", "Questions"])
    out += ["## 3. Section share by era (general papers only; special papers test fewer sections)", ""]
    rows = []
    shares = {}
    for label, lo, hi in ERAS:
        rs = [r for r in recs if in_range(r, lo, hi, True)]
        c = collections.Counter(r["section"] for r in rs)
        shares[label] = {k: c[k] / max(1, len(rs)) for k, *_ in SECTIONS}
    for k, bn, *_ in SECTIONS:
        rows.append([bn] + [f"{shares[label][k]:.1%}" for label, *_ in ERAS])
    out += table(rows, ["Section"] + [label for label, *_ in ERAS])
    out += ["## 4. Section counts in each recent general paper", ""]
    gen = [e for e in exams if e["kind"] == "general" and e["bcs"] >= RECENT[0]]
    out += table([[e["name"], e["questions"]] + [e["sections"].get(k, 0) for k, *_ in SECTIONS] for e in gen],
                 ["Paper", "Total"] + [k for k, *_ in SECTIONS])
    out += ["## 5. Rising and falling subtopics", "",
            "Share of all questions of the general papers of an era, 35th–42nd against 43rd–50th BCS, for subtopics",
            "with at least 8 questions in the two eras together (pp = percentage points). Bangla uses era-stable topic",
            "groups (the `topic` field), because the bank names Bangla subtopics differently for older and newer papers.", ""]
    a = [r for r in recs if in_range(r, 35, 42, True)]
    b = [r for r in recs if in_range(r, 43, 50, True)]
    ca = collections.Counter((r["section"], r["topic"]) for r in a)
    cb = collections.Counter((r["section"], r["topic"]) for r in b)
    diff = []
    for key in set(ca) | set(cb):
        if ca[key] + cb[key] >= 8:
            diff.append((cb[key] / len(b) - ca[key] / len(a), key))
    diff.sort()
    fmt = lambda d, key: (key[1], sec_name[key[0]], ca[key], cb[key], f"{d * 100:+.1f} pp")
    out += ["### Rising", ""] + table([fmt(d, k) for d, k in reversed(diff[-15:])],
                                      ["Subtopic", "Section", "35–42", "43–50", "Change in share"])
    out += ["### Falling", ""] + table([fmt(d, k) for d, k in diff[:15]],
                                       ["Subtopic", "Section", "35–42", "43–50", "Change in share"])
    out += ["## 6. Most-asked subtopics in recent general papers (35th–50th BCS)", ""]
    rec = [r for r in recs if in_range(r, *RECENT, True)]
    for k, bn, *_ in SECTIONS:
        c = collections.Counter(r["topic"] for r in rec if r["section"] == k)
        out += [f"- **{bn}:** " + "; ".join(f"{s} {n}" for s, n in c.most_common(8))]
    out += ["", "## 7. Questions asked in more than one BCS", "",
            "Same question text and same right answer. The list shows the 60 asked most often.", ""]
    seen = {}
    for r in recs:
        if r.get("seen_in"):
            seen.setdefault(norm(r["q"]), r)
    rows = sorted(seen.values(), key=lambda r: (-len(r["seen_in"]), -max(r["seen_in"])))[:60]
    out += table([(len(r["seen_in"]), ", ".join(map(str, r["seen_in"])), sec_name[r["section"]],
                   " ".join(r["q"].split())[:200].replace("|", "/"),
                   (r["o"][r["a"]] if r["a"] is not None else r["at"]).replace("|", "/")[:40]) for r in rows],
                  ["Times", "BCS", "Section", "Question", "Answer"])
    (SKILL / "references" / "exam-patterns.md").write_text("\n".join(out), encoding="utf-8")


BRIEF_START, BRIEF_END = "<!-- PATTERN START (generated by tools/build_data.py) -->", "<!-- PATTERN END -->"
NEGATIVE = re.compile(r"নয়\s*[?–—-]|নয়\s*[?–—-]|নয় কোনটি|নয় কোনটি|\bnot\b|\bexcept\b|\bincorrect\b", re.I)
CATCH_ALL = re.compile(r"(উপরের|উপরোক্ত|ওপরের).*(সব|সকল)|সবগুলো|উভয়(ই|টি|েই)|উভয়(ই|টি|েই)|কোনটি(ই)? ?(নয়|নয়)|কোনোটি(ই)? ?(নয়|নয়)|"
                       r"all of (the above|them|these)|none of", re.I)


def sample_question(rs):
    """A typical recent question: from the newest papers, with a stem of middling length and short options."""
    ok = [r for r in rs if not r.get("issues") and r["a"] is not None and 25 <= len(r["q"]) <= 110
          and "\n" not in r["q"] and "*" not in r["q"] and sum(map(len, r["o"])) <= 110]
    return max(ok, key=lambda r: (max(bcs_of(r)), -abs(len(r["q"]) - 55), r["id"])) if ok else None


def write_brief(recs):
    old = [r for r in recs if in_range(r, 35, 42, True)]
    new = [r for r in recs if in_range(r, 43, 50, True)]
    rec = [r for r in recs if in_range(r, *RECENT, True)]
    n_old = len({e["n"] for r in old for e in r["ex"] if e["kind"] == "general" and 35 <= e["bcs"] <= 42})
    n_new = len({e["n"] for r in new for e in r["ex"] if e["kind"] == "general" and 43 <= e["bcs"] <= 50})
    pct = lambda n, d: f"{100 * n / max(1, d):.0f}%"
    asked_before = sum(1 for r in new if r.get("seen_in") and min(r["seen_in"]) < min(
        e["bcs"] for e in r["ex"] if e["kind"] == "general" and 43 <= e["bcs"] <= 50))
    letters = collections.Counter(r["a"] for r in rec if r["a"] is not None)
    rows, style, samples = [], [], []
    for k, bn, en, _, now, before in SECTIONS:
        a, b, c = ([r for r in x if r["section"] == k] for x in (old, new, rec))
        ca, cb, cc = (collections.Counter(r["topic"] for r in x) for x in (a, b, c))
        diff = sorted(((cb[t] / len(b) - ca[t] / len(a), t) for t in cc if ca[t] + cb[t] >= 8), reverse=True)
        move = lambda items: "; ".join(f"{t} ({pct(ca[t], len(a))} → {pct(cb[t], len(b))})" for _, t in items) or "–"
        rows.append((f"{bn} (`{k}`)", f"{now} ({before})",
                     "; ".join(f"{t} {pct(n, len(c))}" for t, n in cc.most_common(5)),
                     move([d for d in diff if d[0] >= 0.03][:2]), move([d for d in reversed(diff) if d[0] <= -0.03][:2])))
        style.append((f"`{k}`", pct(sum(bool(NEGATIVE.search(r["q"])) for r in c), len(c)),
                      pct(sum(any(CATCH_ALL.search(o) for o in r["o"]) for r in c), len(c))))
        r = sample_question([r for r in b if r["topic"] == cc.most_common(1)[0][0]])
        if r:
            opts = " ".join(f"({'abcd'[i]}) {o}" for i, o in enumerate(r["o"]))
            paper = next(e["n"] for e in sorted(r["ex"], key=lambda e: -e["bcs"]))
            samples.append(f"- `{k}`, {r['topic']}: {' '.join(r['q'].split())} {opts} → **{'abcd'[r['a']]}** ({paper})")
    out = [BRIEF_START, "",
           "**The paper.** 200 MCQs in 2 hours (36 seconds each), four options, +1 for a right answer, −0.50 for a wrong "
           "one, 0 for a blank. Ten sections in a fixed order.", "",
           "**How it got here.** 10th–34th BCS: mostly 100 marks, almost all Bangla, English, Bangladesh, international, "
           "science and math. 35th BCS: 200 marks; geography, computer, mental ability and ethics became full sections. "
           "50th BCS: the marks shifted from Bangla, English and Bangladesh to international, math and ethics.", "",
           f"**What each section asks.** Topic shares are of that section's questions in the {n_old + n_new} general papers "
           f"of the 35th–50th BCS in the bank ({len(rec):,} questions). Rising and falling compare the 35th–42nd "
           f"({n_old} papers) with the 43rd–50th ({n_new} papers), for moves of 3 points or more. The counts behind them "
           "are small, so read them as hints. Special papers (39th, 42nd, 48th, 49th) test fewer sections and are left "
           "out. The bank files questions by subject, so a paper can show one or two more or fewer than the official "
           "marks.", ""]
    out += table(rows, ["Section", "Marks now (35th–49th)", "Most-asked topics", "Rising (share of the section)", "Falling (share of the section)"])
    out += ["**How the questions look.**", "",
            "- One short stem, one fact or one step. It is a direct question (`?`) or an unfinished sentence ending in a dash.",
            "- Options are short and of one kind: four names, four years, four places. The trap is a near neighbour.",
            "- The right answers are spread evenly: " + ", ".join(
                f"{'abcd'[i]} {pct(letters[i], sum(letters.values()))}" for i in range(4)) + ".",
            "- Recall still leads. Recent papers add more \"understand and apply\" questions, mostly in ethics and "
            "international affairs.",
            f"- Word-for-word repeats are rare: {pct(asked_before, len(new))} of the 43rd–50th questions had come in an "
            "earlier BCS. The topics repeat, not the questions, so study the topic around an old question.",
            "- Share of negative stems (\"কোনটি নয়?\", NOT) / of questions with a catch-all option (\"all\", \"both\", \"none of the above\"): "
            + ", ".join(f"{k} {n}/{o}" for k, n, o in style) + ".", "",
            "**One real question from the top topic of each section.**", ""] + samples + ["", BRIEF_END]
    path = SKILL / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    head, rest = text.split(BRIEF_START, 1)
    path.write_text(head + "\n".join(out) + rest.split(BRIEF_END, 1)[1], encoding="utf-8")


if __name__ == "__main__":
    main()
