#!/usr/bin/env python3
"""Zip the skill for upload:  python3 tools/package.py

  dist/bcs-preli-prep.zip          claude.ai: the skill folder is the zip's root (bcs-preli-prep/SKILL.md)
  dist/bcs-preli-prep-gemini.zip   Gemini app: SKILL.md at the zip's first level, and only file types the
                                 Gemini upload dialog lists (MD, PY, TXT): every data/*.json becomes .txt parts
                                 (each a JSON array of at most PART_BYTES), MCQs slimmed to stay under GEMINI_MAX_CHARS
"""
import json, re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "bcs-preli-prep"
PART_BYTES = 300_000
GEMINI_TYPES = {".md", ".py", ".txt"}
GEMINI_MAX_FILES = 100
# Not in Google's help page, but found by testing on gemini.google.com (Dec 2026): skills of 1.43M and 1.69M
# characters uploaded; skills of 1.99M and 2.11M characters failed with "Couldn't upload the skill. Try again."
# The limit follows characters (or tokens), not bytes.
GEMINI_MAX_CHARS = 1_600_000

FILES = [f for f in sorted(SKILL.rglob("*"))
         if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".pyc" and not f.name.startswith(".")]


def json_parts(path, text=None):
    """Split a '[\\n{rec},\\n{rec}\\n]' file into JSON arrays of whole records, each at most PART_BYTES."""
    text = (text if text is not None else path.read_text(encoding="utf-8")).strip()
    if len(text.encode("utf-8")) <= PART_BYTES:
        return [text + "\n"]
    recs = text[1:-1].strip().split(",\n")
    parts, cur, size = [], [], 0
    for r in recs:
        n = len(r.encode("utf-8")) + 2
        if cur and size + n > PART_BYTES - 4:
            parts.append(cur)
            cur, size = [], 0
        cur.append(r)
        size += n
    parts.append(cur)
    return ["[\n" + ",\n".join(p) + "\n]\n" for p in parts]


def short_suggestion_name(stem):
    left, sep, right = stem.partition("--")
    if not sep:
        return stem
    left = left.removesuffix("-suggestion")
    right = right.removesuffix("-suggestion")
    kind = right.split("-")[0]
    if kind in ("mcq", "written", "general"):
        return f"{left}-{kind}"
    return right if right.startswith(left) else f"{left}-{right}"


def slim_mcq(path):
    """mcq.json without what Gemini can do without, so the whole skill stays under GEMINI_MAX_CHARS.
    qbank.load() puts `at`, `sub` and the `ex` details back."""
    recs = []
    for r in json.loads(path.read_text(encoding="utf-8")):
        r.pop("expl", None)
        r.pop("file", None)
        if r.get("a") is not None:
            r.pop("at", None)
        if r.get("sub") == r.get("topic"):
            r.pop("sub", None)
        r["ex"] = [e["n"] for e in r["ex"]]
        recs.append(json.dumps(r, ensure_ascii=False, separators=(",", ":")))
    return "[\n" + ",\n".join(recs) + "\n]\n"


def gemini_entries():
    for f in FILES:
        rel = f.relative_to(SKILL)
        if rel.parts[0] == "data" and f.suffix == ".json":
            parts = json_parts(f, slim_mcq(f) if f.name == "mcq.json" else None)
            if len(parts) == 1:
                yield f"data/{f.stem}.txt", parts[0].encode("utf-8")
            else:
                for i, p in enumerate(parts, 1):
                    yield f"data/{f.stem}-{i:02d}.txt", p.encode("utf-8")
        elif rel.parts[:2] == ("references", "suggestions"):
            yield f"references/suggestions/{short_suggestion_name(f.stem)}{f.suffix}", f.read_bytes()
        else:
            yield rel.as_posix(), f.read_bytes()


def write_claude(out):
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in FILES:
            z.write(f, f.relative_to(SKILL.parent))
    print(f"{out} ({out.stat().st_size / 1e6:.1f} MB, {len(FILES)} files)")


def write_gemini(out):
    out.parent.mkdir(exist_ok=True)
    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name, data in gemini_entries():
            info = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            z.writestr(info, data, zipfile.ZIP_DEFLATED)
            count += 1
    print(f"{out} ({out.stat().st_size / 1e6:.1f} MB, {count} files)")


def check_gemini(out):
    """The limits from support.google.com/gemini/answer/17094296 and /18977944."""
    errors = []
    with zipfile.ZipFile(out) as z:
        infos = z.infolist()
        names = [i.filename for i in infos]
        if "SKILL.md" not in names:
            errors.append("SKILL.md is not at the zip's first level")
        if len(infos) > GEMINI_MAX_FILES:
            errors.append(f"{len(infos)} files, the limit is {GEMINI_MAX_FILES}")
        chars = sum(len(z.read(i).decode("utf-8")) for i in infos)
        print(f"  {chars:,} characters in all (Gemini refused 1.99M; keep under {GEMINI_MAX_CHARS:,})")
        if chars > GEMINI_MAX_CHARS:
            errors.append(f"{chars} characters; above about {GEMINI_MAX_CHARS} the Gemini upload fails")
        if len(set(names)) != len(names):
            errors.append("duplicate paths")
        for i in infos:
            p = Path(i.filename)
            if p.suffix not in GEMINI_TYPES or p.name.startswith(".") or "__pycache__" in p.parts:
                errors.append(f"file type Gemini may refuse: {i.filename}")
        skill = z.read("SKILL.md").decode("utf-8") if "SKILL.md" in names else ""
    m = re.match(r"---\n(.*?)\n---\n(.*\S)", skill, re.S)
    if not m:
        errors.append("SKILL.md has no frontmatter or no instructions")
    else:
        fm = dict(line.split(": ", 1) for line in m.group(1).splitlines() if ": " in line)
        name, desc = fm.get("name", ""), fm.get("description", "")
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
            errors.append(f"name {name!r} is not kebab-case of at most 64 characters")
        if not 1 <= len(desc) <= 1024:
            errors.append(f"description is {len(desc)} characters, the limit is 1024")
    for e in errors:
        print(f"  Gemini check failed: {e}")
    return not errors


write_claude(ROOT / "dist" / "bcs-preli-prep.zip")
gemini = ROOT / "dist" / "bcs-preli-prep-gemini.zip"
write_gemini(gemini)
sys.exit(0 if check_gemini(gemini) else 1)
