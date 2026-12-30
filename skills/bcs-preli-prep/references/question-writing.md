# Writing new BCS preliminary questions

Read this before you write any new question: for a mock test, for practice on a topic, or for the static and
dynamic questions of a news digest. The goal is a question that a BCS setter could have printed. It must look like
the real paper, test a fact or skill that the real paper tests, and have exactly one right answer.

All figures below were measured on the 2,382 questions of the general preliminary papers from the 35th to the 50th
BCS in `data/mcq.json`.

## What every question looks like

- **Four options, (a)–(d).** Spread the right answers evenly. In real papers they fall a 23%, b 27%, c 28%, d 22%.
- **Short options.** Most options are 9–13 characters: a name, a year, a number, a short phrase. Long options appear
  only in ethics, mental ability and analytical questions.
- **Two stem styles.** A direct question ending in `?`, as in "বাংলাদেশের GDP কোন সংস্থা হিসাব করে?". Or an
  unfinished sentence ending in a dash that the option completes, as in "সেরিকালচার বলতে বোঝায়-". The dash style
  is common in Bangla, Bangladesh affairs, science and ethics, and in English as `––`.
- **Negative stems** ("কোনটি সঠিক নয়?", "Which is NOT…") make up about 5–11% of a section. Do not overuse them.
- **Catch-all options** ("উপরের সবগুলো", "উভয়ই", "কোনটিই নয়") belong to computer and ICT (about 22% of questions; about
  9% have "all of the above") and ethics (about 9%). Elsewhere they are rare (0–6%).
- **Statement sets** (i, ii, iii, "নিচের কোনটি সঠিক") are almost absent from BCS preliminaries (0–4%). Avoid them.

## Language and digits by section

| Section | Language of the stem | Digits |
|---|---|---|
| বাংলা | Bangla | Bangla digits when a number appears (rare) |
| English | English | English |
| বাংলাদেশ বিষয়াবলি, আন্তর্জাতিক বিষয়াবলি, ভূগোল | Bangla, with English names or abbreviations in brackets: "অক্সফাম (Oxfam)" | Bangla digits (years, numbers) |
| বিজ্ঞান | Bangla, with English technical terms where usual | Bangla digits mostly |
| কম্পিউটার | Bangla, with English technical terms (RAM, IPv6, SQL) | mixed; English in code, formulas and binary |
| গাণিতিক যুক্তি | Bangla | English digits in about 80% of questions (equations, powers, fractions) |
| মানসিক দক্ষতা | Bangla | Bangla digits in about half |
| নৈতিকতা | Bangla, with English terms for concepts ("SMART Bangladesh", "Good Governance") | rare |

Write Bangla in standard spelling (বাংলা একাডেমি প্রমিত বানান). Keep the setter's register: formal and short.

## What each section tests (35th–50th BCS, most-asked first)

- **বাংলা (30 marks):** writers and their works, pen names and titles (উপাধি, ছদ্মনাম), ancient and medieval
  literature (চর্যাপদ, মঙ্গলকাব্য), novels and poems, word meanings, spelling, সন্ধি, সমাস, প্রকৃতি-প্রত্যয়,
  ধ্বনি ও বর্ণ, পদ ও কারক.
- **English (30):** vocabulary (synonym, antonym, spelling, meaning), parts of speech, prepositions, clauses and
  sentence types, idioms and phrases, plus literature: poets, dramatists, novelists, works, characters, movements.
- **বাংলাদেশ (25):** history and the Liberation War (largest), the constitution (articles, amendments, offices),
  the economy (institutions, sectors, five-year plans), geography and agriculture, culture and ethnic groups.
- **আন্তর্জাতিক (25):** international organisations and treaties (headquarters, founding, members, heads),
  geopolitics, security and conflicts (rising), climate diplomacy (COP, UNFCCC), the world economy (IMF, SDR).
- **ভূগোল (10):** disaster management (cyclones, floods, earthquakes, the Standing Orders on Disaster), world and
  regional geography, landforms, the atmosphere, environment and conservation.
- **বিজ্ঞান (15):** biology (largest), physics, chemistry and energy, space and modern technology.
- **কম্পিউটার (15):** networks and the internet, software, algorithms and security, hardware and I/O, digital
  logic and number systems, databases and the cloud, AI and other modern technology.
- **গাণিতিক যুক্তি (20):** algebra, arithmetic (profit and loss, percentage, ratio, time and work), geometry and
  trigonometry, sets, permutations and binomials, sequences and series, inequalities, probability and statistics.
- **মানসিক দক্ষতা (15):** analogy, coding and word puzzles, spatial and figure reasoning, number puzzles,
  mechanical reasoning, direction, clock and calendar.
- **নৈতিকতা (15):** good governance (transparency, accountability), ethics and professional conduct, values,
  rights and citizenship. Recent papers ask concept-and-application questions ("which value is most important
  when…") rather than definitions only.

For any subtopic, look at real questions first: `python3 scripts/search.py --section <key> --sub <text> --bcs 43-50`.

## Recent style (45th–50th BCS)

Recent papers ask more "understanding" questions alongside pure recall. For example, an international affairs
question asks which cyber threat has become increasingly significant in security debates, and an ethics question
asks which side of national development values and good governance make more sustainable. Keep about a third of a
section in this style and the rest as crisp fact questions, which still dominate.

## Rules for a genuine new question

1. **New, not reworded.** Pick a fact or skill the paper tests, then ask it from a new angle, about a related fact,
   or with new numbers. Never change a few words of a real question and call it new.
2. **Check every fact** with a reliable source (official sites, reference works) before writing the key. If you
   cannot check a fact, do not use it.
3. **Exactly one right option.** The distractors come from the same category (four cities, four years, four
   organisations). Each one should be plausible, and the trap should be a real confusion: neighbouring years, a
   sister organisation, a similar-sounding name.
4. **Durable facts.** Prefer facts that will still hold a year later. If a number changes (population, GDP,
   rankings), name the source and year in the stem, as in "অর্থনৈতিক সমীক্ষা ২০২৫ অনুযায়ী…".
5. **Mathematics:** solve it fully, and build the wrong options from typical mistakes (wrong sign, a missed step).
   The question must be solvable in about a minute without a calculator.
6. **Label new questions as newly written**, and give a short Bangla explanation for each answer in the key.

## Proving that a question is new

Before you keep a question, search the bank for its key fact:

```
python3 scripts/search.py --text "<key word>" --question-only --limit 10
```

- Use the most specific word: a name, a term, a number with its unit. `--text` matches plain substrings, so a short
  word like `RSA` also matches "Versailles". Read the hits rather than counting them.
- Try spelling variants: ী/ি, ূ/ু, য়/য, গ্রেফতার/গ্রেপ্তার, English and Bangla spellings of a name.
- If the same fact was asked, drop your question or move to a related fact that was not asked. If only the concept
  overlaps (a definition was asked and your question applies it), keep it and say so in the explanation.

## Facts under change

Some "durable" facts are being changed by new laws, ordinances or reform commissions: constitutional articles,
central bank laws, election rules. Check the current status on the web before you use one. If a change is pending,
ask about the settled part, or name the law and its year in the stem.

## Mock test layout

Section order and counts follow the current marks: বাংলা 30, English 30, বাংলাদেশ 25, আন্তর্জাতিক 25, ভূগোল 10,
বিজ্ঞান 15, কম্পিউটার 15, গাণিতিক যুক্তি 20, মানসিক দক্ষতা 15, নৈতিকতা 15. That makes 200 marks in 2 hours,
with −0.50 for each wrong answer. `python3 scripts/mock_test.py --blueprint --n <N> --seed <S>` plans the slots,
gives real model questions for each topic, and gives the letter where each right answer should sit, so the key is
balanced. The blueprint is your working plan; do not paste it to the user. A new seed gives different topics for
small sets.

Present a set like this:

1. A one-line header in Bangla: number of questions, marks, time (36 seconds per question), and the marking rule
   (+1, −0.50).
2. For a short set, one line with the section counts, and one sentence on why: the counts follow the marks, so at
   small sizes a 20-mark section can get the same count as a 15-mark one.
3. The questions, grouped by section in the official order, numbered straight through.
4. Then a separator, and the answer key with a short Bangla explanation for each answer. Name the trap where there
   is one, and say which questions are newly written.
