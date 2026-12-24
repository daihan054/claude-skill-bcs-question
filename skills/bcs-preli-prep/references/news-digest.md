# Daily news digest for the BCS preliminary

Use this when the user asks for BCS-relevant news from today's (or a given day's) newspapers, for example "আজকের
পত্রিকা থেকে বিসিএসে আসতে পারে এমন খবর দাও" or "Daily Star আর প্রথম আলো থেকে ডেইলি নিউজ বিশ্লেষণ". The
default is 5 news items from The Daily Star and 5 from Prothom Alo, in the exact format below. If the user names
other papers, a different number or a different date, follow that and keep the same layout.

## 1. Get the real news first

You need web access (web search or page fetch). Never invent a headline, a link or a fact. If you cannot reach the
web, say so and ask the user to paste the headlines and links.

- Work out today's date in Bangladesh time (UTC+6), or the date the user asks for.
- **The Daily Star** (https://www.thedailystar.net): open the home page or the section pages (news/bangladesh,
  business, environment, world, tech-startup, opinion), or search the site for the date. Keep each article's real
  URL.
- **Prothom Alo** (https://www.prothomalo.com): open the home page or its sections (বাংলাদেশ, বিশ্ব, অর্থনীতি,
  মতামত, বিজ্ঞান ও প্রযুক্তি), or search the site for the date. Keep each article's real URL.
- Open each article you pick and read it. Write the summary from the article, not from the headline. If your
  fetch tool returns a summary of the page rather than its text, use only facts it states plainly.
- An article counts as that day's if the paper published or updated it on that date (Bangladesh time). Opinion and
  long-read pieces of that date count when they carry lasting facts. Home pages often show only relative times
  ("২ ঘণ্টা আগে"); confirm the date on the article page.
- If the same story is in both papers, use it once and pick a different story from the other paper.
- Use only that day's articles. If a site blocks you, try web search with the site name and date. If that fails
  too, tell the user which paper you could not read; do not fill the gap with another source without saying so.
- Summarise in your own words. Do not copy the article's sentences.

## 2. Pick news that BCS can ask about

Prefer, in this order:

1. The constitution, elections, the courts, state institutions, laws and ordinances, reform commissions.
2. The economy: the budget, GDP, inflation, remittance, exports, the central bank, mega projects, energy, ports.
3. International organisations, treaties, summits and conflicts, and Bangladesh's foreign relations.
4. Climate, environment and disasters: COP, cyclones, rivers, the Sundarbans, ecosystems.
5. Science, health and technology: space, AI, cyber security, vaccines, new discoveries.
6. Culture, literature, language, heritage, awards and prizes, and notable deaths of national figures.

Skip crime, party quarrels, gossip, sports scores (unless a record or a first), and stories that leave no lasting
fact. Spread the 10 items over different sections of the preliminary, not all politics. Do not force a section:
if the day has no BCS-worthy computer or science story, leave that section out for the day.

## 3. Write the questions

For each news item, before writing, find the static topic behind it and check how BCS has asked about that topic:

```
python3 scripts/search.py --text "<key word>" --bcs 35-50 --limit 10
python3 scripts/search.py --section <section> --sub "<subtopic>" --bcs 35-50 --limit 10
```

Search with one short word at a time, such as a river, an organisation or an article of the constitution.
`--text` matches plain substrings, so long phrases miss ("জাতিসংঘের মহাসচিব" finds nothing while "মহাসচিব" finds
many). Try spelling variants (রপ্তানি/রপ্তানী, Bangla and English names), and add `--question-only` when the
explanations bring in unrelated hits. Use what comes up to choose the facts that recur.

The bank ends with the 50th BCS and does not cover every current-affairs topic: for example LDC graduation, the
policy rate, Rooppur, the Padma Bridge and the metro rail give few or no hits. When the bank has nothing on the exact
topic, do not drop a good news item for that alone. Use the nearest topic the bank does have (the wider
organisation, treaty, region or concept), or a standard topic of the BCS syllabus. Then pick the static facts that
BCS asks about that wider topic.

The rules, from the user:

1. **Static questions (ক)** come from the topic behind the news that has come up again and again in the last ten
   years of BCS (35th–50th). Do not write childish one-word "কী?" or "কোথায়?" questions.
2. **Dynamic questions (খ)** come from the lasting facts of this news, so that they can be asked the same way a year
   later. Do not make the reader memorise today's date or today's numbers.
3. **Traps:** where there is a trap, add a short note beside the answer on why it is a trap. For example:
   গঙ্গা = পদ্মা, যমুনা = ব্রহ্মপুত্র, গুলিয়ে ফেলো না।
4. **Keep the preliminary marks in mind:** 200 marks, −0.5 for each wrong answer. বাংলা ৩০, ইংরেজি ৩০, বাংলাদেশ
   ২৫, আন্তর্জাতিক ২৫, ভূগোল ১০, বিজ্ঞান ১৫, কম্পিউটার ১৫, গণিত ২০, মানসিক দক্ষতা ১৫, নৈতিকতা ১৫. Weight the
   picks towards the heavy sections, and still cover the light ones over the week.

Check every answer before you write it. For static facts, compare with the bank's own explanation
(`search.py --text <word> --explain`) or a reliable reference. For facts from the news, confirm them in the article
itself, and for names, dates and numbers also in a second source when you can. If you are not sure, leave the
question out and write another.

Writing conventions:

- Keep Daily Star headlines as published (English). For Prothom Alo, use the article's own headline, without the
  small kicker line above it. Write summaries, questions and answers in Bangla, with Bangla digits; English stays
  only in names, abbreviations and units (IAEA, MW).
- A static question asks for reasoning, a comparison or a linked second fact, not one bare word. For example, ask
  "আন্তর্জাতিক আণবিক শক্তি সংস্থা (IAEA) কোন সংস্থার কাছে প্রতিবেদন দেয় এবং এর সদর দপ্তর কোথায়?" rather than
  only "IAEA-এর সদর দপ্তর কোথায়?".
- You may end a static question's line with the BCS where its topic was asked, in brackets: `[৪৪তম বিসিএস]`.
  Keep it that short; it is the only addition the format allows besides a trap note.

## 4. Output format (exactly this, nothing outside it)

Number the items ১ to ১০ in Bangla digits. Every item has exactly 5 static and 5 dynamic questions. Write nothing
before or after the format: no introduction, no closing note, no sources list. The links inside the format are the
sources.

```
# Daily Star থেকে ৫টি খবর

## ১. [নিউজের টাইটেল]
লিংক: [নিউজের লিংক]
সারাংশ: [২-৩ লাইনে সারাংশ]

### ক) পেছনের স্ট্যাটিক টপিক থেকে ৫টি প্রশ্ন
- প্রশ্ন: ...? উত্তর: ...
- প্রশ্ন: ...? উত্তর: ...
- প্রশ্ন: ...? উত্তর: ...
- প্রশ্ন: ...? উত্তর: ...
- প্রশ্ন: ...? উত্তর: ...

### খ) এই খবর থেকে সরাসরি ৫টি প্রশ্ন
- প্রশ্ন: ...? উত্তর: ...
- প্রশ্ন: ...? উত্তর: ...
- প্রশ্ন: ...? উত্তর: ...
- প্রশ্ন: ...? উত্তর: ...
- প্রশ্ন: ...? উত্তর: ...

## ২. [নিউজের টাইটেল]
... একইভাবে স্ট্যাটিক ৫টা + ডাইনামিক ৫টা

## ৩. [নিউজের টাইটেল]
... একইভাবে

## ৪. [নিউজের টাইটেল]
... একইভাবে

## ৫. [নিউজের টাইটেল]
... একইভাবে

# প্রথম আলো থেকে ৫টি খবর

## ৬. [নিউজের টাইটেল]
লিংক: [নিউজের লিংক]
সারাংশ: [২-৩ লাইনে সারাংশ]

### ক) পেছনের স্ট্যাটিক টপিক থেকে ৫টি প্রশ্ন
- প্রশ্ন: ...? উত্তর: ...
... মোট ৫টা

### খ) এই খবর থেকে সরাসরি ৫টি প্রশ্ন
- প্রশ্ন: ...? উত্তর: ...
... মোট ৫টা

## ৭. [নিউজের টাইটেল]
... একইভাবে

## ৮. [নিউজের টাইটেল]
... একইভাবে

## ৯. [নিউজের টাইটেল]
... একইভাবে

## ১০. [নিউজের টাইটেল]
... একইভাবে
```

In the real output, write out all five questions in every block. The "... একইভাবে" and "... মোট ৫টা" lines are only
the template's shorthand. A trap note goes on the same line, after the answer: `উত্তর: যমুনা (ফাঁদ: ...)`.

## 5. Check before sending

- 10 items in total, 5 per paper; each has a real link, a 2–3 line summary, 5 static and 5 dynamic questions.
- No dynamic question depends on today's date or a number that will change soon.
- Every static question's topic is one BCS asks about (seen in `search.py`, or the nearest wider topic when the
  bank has nothing exact), and none is a one-word child-level question.
- No story appears twice, and no section is forced in without a fitting story.
- All answers are checked, and the traps are marked.
