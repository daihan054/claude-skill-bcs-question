---
name: bcs-preli-prep
description: BCS preliminary (বিসিএস প্রিলিমিনারি) exam preparation from a bank of 5,000+ real BCS MCQs (10th–50th BCS) tagged by paper, section and subtopic, with explanations. Use it to explain the BCS question pattern and how it changed (what recent BCS papers ask, what they asked before, which areas are rising), give a preli suggestion, show previous BCS questions, build a mock test with the official marks (200, −0.5), write genuinely new questions in the exact BCS style, or make a daily news digest of BCS-relevant news from The Daily Star and Prothom Alo with static and dynamic questions. Use this skill whenever the user mentions BCS, বিসিএস, preli/প্রিলি, PSC/পিএসসি preliminary, a BCS mock test or model test, a BCS suggestion, previous BCS questions, or asks for today's newspaper news for BCS (ডেইলি নিউজ, কারেন্ট অ্যাফেয়ার্স, উত্তরণ স্টাইল), in English, Bangla or Banglish, even if they don't name the skill.
---

# BCS preliminary prep

This skill turns a bank of real BCS preliminary questions into answers a candidate can act on. Lean on the data:
count before you call something important, fetch the real question before you quote it, and say which BCS it came
from.

## What is inside

| Path | What it holds |
|---|---|
| `data/mcq.json` | JSON array, one MCQ per line: `id`, `section` (one of the ten preliminary sections), `subject` (bank file), `sub` (subtopic as the bank names it), `topic` (era-stable group: the same as `sub` except in Bangla, where the bank names subtopics differently for older and newer papers), `q`, `o` (4 options), `a` (index of the right option, 0 = a; null when BPSC cancelled it or no option is right), `at` (answer text), `ex` (papers: `n` name, `bcs` number, `date`, `kind` general/special/cancelled), `expl` (the bank's own Bangla explanation), `seen_in` (BCS numbers, when the same question came in more than one BCS), `issues` (data warnings), `file` (GitHub page) |
| `data/exams.json` | every paper: `name`, `bcs`, `date`, `kind`, `note`, `questions`, `sections`, `subjects` |
| `references/exam-patterns.md` | measured patterns: mark distribution (current and 35th–49th), papers in the bank, section share by era, per-paper section counts, rising and falling subtopics, questions repeated across BCS. Read it for any pattern or suggestion question. |
| `references/syllabus.md` | section → subject → subtopic, with all-time and recent counts |
| `references/question-writing.md` | how real BCS questions look, section by section, and the rules for writing new ones. Read it before writing any new question. |
| `references/news-digest.md` | the daily newspaper digest: how to find the news, which news to pick, the user's exact output format and rules. Read it whenever the user asks for news. |
| `scripts/search.py`, `scripts/stats.py`, `scripts/mock_test.py` | Python 3 standard library only; run them from this skill's folder. `--help` lists the options. |

Section keys: `bangla`, `english`, `bangladesh`, `international`, `geography`, `science`, `computer`, `math`,
`mental`, `ethics`. Shared filters: `--section`, `--subject`, `--sub` (matches subtopic or topic), `--text` (plain
substrings in question, options and explanation; add `--question-only` to skip the explanation), `--bcs 43-50`,
`--kind general|special`, `--repeated`, `--clean`. `search.py` shows a question printed in several BCS once, with
all its papers (`--all-records` to see every copy).

**Marks.** From the 50th BCS: বাংলা 30, English 30, বাংলাদেশ 25, আন্তর্জাতিক 25, ভূগোল 10, বিজ্ঞান 15, কম্পিউটার
15, গাণিতিক যুক্তি 20, মানসিক দক্ষতা 15, নৈতিকতা 15. That makes 200 marks in 2 hours, and each wrong answer costs
0.50. From the 35th to the 49th BCS the split was 35 / 35 / 30 / 20 / 10 / 15 / 15 / 15 / 15 / 10. Before the 35th
BCS the preliminary had 100 marks and a different syllabus.

## Tasks

### 1. "What is the BCS pattern? What comes now, what came before, which areas are rising?"

1. Read `references/exam-patterns.md` (sections 3–7).
2. For the slice the user asks about, run `python3 scripts/stats.py` with filters. Use `--bcs 43-50 --kind general`
   for recent papers and `--compare` for 35th–42nd against 43rd–50th (`--eras 13-34,43-50` for other eras).
   `--section <key> --compare` gives the rising and falling topics of one section, as shares within it.
3. Answer with numbers: section shares by era, the most-asked subtopics, rising and falling subtopics, repeated
   questions, and how the style changed (more analytical questions in ethics and international affairs). Say how
   many papers the numbers rest on.
4. Caveats to state when relevant:
   - Compare topics (`topic`), not raw Bangla subtopics: the bank names Bangla subtopics differently for older and
     newer papers, so a raw Bangla subtopic at 0 in one era is usually only renamed.
   - Special BCS papers (39th, 42nd, 48th, 49th) test fewer sections. Use `--kind general` for preliminary
     patterns.
   - The bank holds 182 questions of the 50th BCS, not all 200, and the gaps are uneven (geography 5 of 10, math
     14 of 20, mental ability 10 of 15, Bangladesh 21 of 25). The new marks plan rests on this one partial paper, so
     use the official marks for planning and the 50th BCS counts only as a hint of style.
   - Exact repeats across BCS are few (`seen_in`); the same idea asked in new words is far more common. Group
     related questions by `--text` before calling a fact "repeated".

### 2. "Give me a BCS preli suggestion"

Combine the current marks with the measured pattern. For each section, rank subtopics by recent frequency and by
the trend, put repeated questions first, and point out sections where a few marks need little study (ethics,
geography, computer). Give a study order. Say that a suggestion is a probability, not a promise.

### 3. "Show previous BCS questions"

Run `python3 scripts/search.py` with filters: `--random N` for practice, `--no-answers` for self-testing,
`--explain` to add the bank's explanation, `--repeated` for questions asked more than once. Show the questions
exactly as printed. Do not reword or "fix" them; if one looks wrong, say so in a note under it. Keep the "Asked
in" line.

### 4. "Make a mock test"

- **From real questions:** run `python3 scripts/mock_test.py --n 200 --seed N` (use a new seed for each set; `--n 50`
  gives a mini mock in the same proportions). It uses recent general papers, keeps the official section counts and
  leaves out damaged records. Show the paper, then the answer key.
- **New questions in the exact pattern:** read `references/question-writing.md`. Then run
  `python3 scripts/mock_test.py --blueprint --n <N> --seed N` for the section and subtopic slots, with real model
  questions for each and the letter each right answer goes to. Write one new question for every slot and follow
  every rule in the writing guide: new rather than reworded (prove it with the search recipe there), facts checked,
  exactly one right answer, durable facts. Lay the set out as the guide's "Mock test layout" says, and label it as
  newly written.
- If the user sends back answers, grade them (+1 right, −0.50 wrong, 0 blank), give the score by section, and
  explain the wrong ones.

### 5. Daily news digest ("আজকের পত্রিকা থেকে বিসিএসের খবর")

Read `references/news-digest.md` and follow it exactly. It needs web access to read the actual papers of the day.
Its output format is the user's own, so keep it exactly as written. Use `search.py --text` to tie each news item to
the BCS topics behind it.

### 6. Explain a question or topic

Find the question with `search.py --text`. Use the bank's explanation (`expl`) as a base, check anything
time-sensitive, and explain in simple Bangla.

## Damaged records

About 2% of records carry `issues`:

- `figure-missing`: a picture question whose picture is not in the bank.
- `passage-not-included`: an English reading question whose passage is left out for copyright.
- `cancelled-by-bpsc`: BPSC cancelled the question.
- `no-correct-option`: none of the printed options is right; `at` says what is.
- `duplicate-options`: two options are printed the same.

Use these records only with their warning, never as clean practice. `mock_test.py` and `--clean` leave them out.

## Good habits

- Reply in the user's language. Use Bangla script for Bangla or Banglish; keep English questions in English.
- Prefer measured numbers over impressions, and say where they come from ("৪৩তম–৫০তম বিসিএসের ৬টি সাধারণ
  প্রিলিতে …").
- The bank covers BCS papers up to the 50th BCS (January 2026). For anything newer, say the bank does not have it
  and search the web if you can.
- Facts that change (people in office, statistics, rankings) may be out of date in old questions. Check them before
  you teach them as current.
- If the scripts cannot run, the data files are JSON arrays with one record per line; grep them. In the Gemini
  upload the data is split into `data/mcq-NN.txt` and `data/exams.txt` parts, slimmed to fit Gemini's upload size:
  no `expl` or `file`, and `ex` holds paper names only (`exams.txt` has their number, date and kind). The scripts
  read either form and fill the fields back in, but there `--explain` has no bank explanation to print, so
  explain from what you know and check time-sensitive facts.
