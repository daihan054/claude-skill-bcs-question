# bcs-preli-prep: an AI skill for the BCS preliminary exam

This skill gives an AI assistant (Claude, Gemini, Antigravity and other agents) a bank of real BCS preliminary
questions: 5,000+ MCQs from the 10th to the 50th BCS, each tagged with its paper, section and subtopic, with a
Bangla explanation.

With the skill installed, the AI can:

- **explain the BCS question pattern**: what recent papers ask, what older papers asked, which sections and
  subtopics are rising or falling, and which questions come back. It answers with real counts.
- **give a preliminary suggestion** in the current marks plan (200 marks, −0.50 for each wrong answer);
- **show previous BCS questions** exactly as printed, with the paper each came from;
- **build a mock test** in the official section marks, either from real questions or with **genuinely new
  questions** written in the exact BCS style, with an answer key, and grade your answers;
- **make a daily news digest** from The Daily Star and Prothom Alo: 10 BCS-relevant news items, each with 5 static
  and 5 dynamic questions, in a fixed format.

The data comes from the question bank at
[daihan054/BCS-question-bank](https://github.com/daihan054/BCS-question-bank). The skill uses the open Agent Skills
format (a `SKILL.md` file plus data and Python scripts), so the same folder works in Claude Code, claude.ai, the
Gemini app, Google Antigravity and other agents.

## Install

> **AI agents:** read [AGENTS.md](AGENTS.md) and follow the section for the tool you run in.

| Where | How | Who does it |
|---|---|---|
| Claude Code | Give it the repo link and ask it to install the skill | the agent |
| Google Antigravity | Give it the repo link and ask it to install the skill | the agent |
| Other coding agents (Codex, Gemini CLI, Cursor …) | Give it the repo link and ask it to install the skill | the agent |
| claude.ai | Add this repo as a plugin marketplace once, or upload the zip | you, once |
| Gemini app (gemini.google.com) | Upload the Gemini zip once | you, once |

After you install it once, every new chat or session can use the skill. The AI uses it on its own when your question is
about these exams. You don't need to paste the link again.

### Let your agent install it (Claude Code, Antigravity and other agents)

Paste this into the agent's chat:

```
Install the skill from https://github.com/daihan054/claude-skill-bcs-question — follow its AGENTS.md.
```

The agent reads [AGENTS.md](AGENTS.md) and runs the right commands for itself. Then start a new session.

If you prefer to do it by hand, use the commands below.

**Claude Code: as a plugin (recommended, easy to update)**

```
/plugin marketplace add daihan054/claude-skill-bcs-question
/plugin install bcs-preli-prep@daihan-bcs-skills
```

The same works from a terminal: `claude plugin marketplace add …` and `claude plugin install …`. Then run
`/reload-plugins` or start a new session. `/plugin` or `claude plugin list` shows it, and
`/bcs-preli-prep:bcs-preli-prep` calls it by name. To update, run
`claude plugin marketplace update daihan-bcs-skills`.

**Claude Code, Antigravity or any agent: copy the skill folder**

```bash
git clone --depth 1 https://github.com/daihan054/claude-skill-bcs-question.git
cd claude-skill-bcs-question
python3 install.py --target claude         # Claude Code, all projects:   ~/.claude/skills/
python3 install.py --target antigravity    # Antigravity, all workspaces: ~/.gemini/config/skills/
python3 install.py --target agents         # shared Agent Skills folder:  ~/.agents/skills/
```

Add `--project <folder>` to install for one project only, or `--uninstall` to remove the skill. To update, run
`git pull` and then the same command again. In Claude Code, use either the plugin or the copied folder, not both.

### claude.ai (web and desktop app)

A Claude chat cannot install a skill into your account. You do it once, then every chat has it.

1. Turn on **Settings → Capabilities → Code execution and file creation**. Skills need it.
2. Open **Customize → Plugins** (or **Plugins** in the sidebar) and click **Add → Add marketplace**.
3. Enter `daihan054/claude-skill-bcs-question`. Then install **bcs-preli-prep** from that marketplace.
4. Or upload the zip instead: download
   [bcs-preli-prep.zip](https://github.com/daihan054/claude-skill-bcs-question/raw/main/dist/bcs-preli-prep.zip),
   then choose **Plugins → Add → Upload plugin**, or **Customize → Skills → + → Create skill → Upload a skill**.

Skills work on the Free, Pro, Max, Ultra, Team and Enterprise plans. On Team and Enterprise plans an owner may have
to allow them first. Help pages:

- [Use skills in Claude](https://support.claude.com/en/articles/12512180-using-skills-in-claude)
- [Use plugins in Claude](https://support.claude.com/en/articles/13837440-use-plugins-in-claude)
- [How to create custom skills](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)

### Gemini app (gemini.google.com)

The Gemini app takes skills in the same `SKILL.md` format, but only as an upload. Pasting the link in a chat is not
enough, because a skill's data files can be added only by uploading them.

1. Download [bcs-preli-prep-gemini.zip](https://github.com/daihan054/claude-skill-bcs-question/raw/main/dist/bcs-preli-prep-gemini.zip). Use this Gemini zip, not the claude.ai one,
   and do not upload the `skills/bcs-preli-prep` folder itself. The Gemini zip is built to pass Gemini's upload checks:
   `SKILL.md` sits at its first level, it holds only `.md`, `.py` and `.txt` files (the file types the upload dialog
   lists), the large JSON data is split into `.txt` parts of under 300 KB each, and it has no hidden files such as
   `.DS_Store`. It is also slimmed to under 1.6 million characters of text, because Gemini refuses a larger skill:
   it holds all 5,432 MCQs with their answers, papers and subtopics, but not the bank's long explanations, so in
   Gemini the explanations come from Gemini itself.
2. In Gemini, open **Customize → Skills**. If you don't see Customize, look under **More**.
3. Click **Create → Upload** and choose the zip. Do not unzip it first.
4. Keep the skill switched on. Gemini then uses it on its own, or you can call it by typing `/` or `@` in a chat.

"Couldn't upload the skill. Try again." is what Gemini shows when a skill is too big. Testing showed that the limit is
about 1.7–2 million characters of text in all (Google's help page names only 100 MB), which is why the Gemini zip is a slimmed
copy. If you uploaded an older, larger Gemini zip, delete that skill and upload the current one. If it still fails,
open an issue with a screenshot of the error.

Uploading works in the Gemini web app and the Mac app. Help pages:

- [Create & manage skills](https://support.google.com/gemini/answer/17094296)
- [Transfer skills from other platforms](https://support.google.com/gemini/answer/18977944)

### Claude API

Upload the skill folder through the Skills API, and use it with the code execution tool. See
[Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) and the
[Skills guide](https://platform.claude.com/docs/en/build-with-claude/skills-guide).

## Example prompts

You can write in English, Bangla or Banglish. The AI answers in Bangla script when you write in Bangla or Banglish.

- `Recent BCS e ki dhoroner question ashe, age ki ashto? Kon section e question barche?`
- `৪৫তম থেকে ৫০তম বিসিএসে আন্তর্জাতিক বিষয়াবলি থেকে কী কী এসেছে?`
- `BCS preli er jonno ekta suggestion dao, kon topic must`
- `Ekta 200 marks er BCS mock test banao, exact pattern e notun question diye, answer key shoho`
- `সংবিধান থেকে বিগত বিসিএসের প্রশ্নগুলো দাও, উত্তর লুকিয়ে`
- `আজকের Daily Star আর Prothom Alo থেকে বিসিএসের জন্য ডেইলি নিউজ বিশ্লেষণ দাও`

The daily news digest needs an AI that can browse the web (Claude with web search, Gemini, or an agent with web
access).

## What is inside

```
skills/bcs-preli-prep/                      the skill itself (Agent Skills format)
  SKILL.md                                  what the AI reads first: tasks and rules
  data/mcq.json                             the questions: a JSON array, one record per line
  data/exams.json                           every BCS paper: date, kind, section and subject counts
  references/section-patterns.md            how each section is set: question types, traps, changes
  references/exam-patterns.md               measured patterns: marks, section share by era, trends, repeats
  references/syllabus.md                    section -> subject -> subtopic counts
  references/question-writing.md            how real BCS questions look, and rules for new ones
  references/news-digest.md                 the daily newspaper digest: workflow and exact format
  scripts/search.py, stats.py, mock_test.py search, pattern statistics and mock-test builder
                                            (Python 3, standard library only)
AGENTS.md                                   install steps written for AI agents
install.py                                  copies the skill into an agent's skills folder
.claude-plugin/marketplace.json, plugin.json  the Claude Code / claude.ai plugin (this repo is the plugin)
dist/bcs-preli-prep.zip                     the skill zipped for claude.ai (folder at the zip root)
dist/bcs-preli-prep-gemini.zip              the skill zipped for the Gemini app (SKILL.md at the zip root,
                                            slimmed data split into .txt parts)
tools/build_data.py, package.py             rebuild the data from the question bank, and the zips
```

You can also run the scripts yourself from the skill folder:

```bash
cd skills/bcs-preli-prep
python3 scripts/stats.py --bcs 43-50 --kind general
python3 scripts/stats.py --section international --compare
python3 scripts/search.py --section bangladesh --sub সংবিধান --bcs 40-50 --no-answers
python3 scripts/mock_test.py --n 200 --seed 7
python3 scripts/mock_test.py --blueprint --n 200
```

Each script lists its options with `--help`.

## Updating the data

When the question bank gets new papers, rebuild the data and the zips, then commit:

```bash
python3 tools/build_data.py --repo /path/to/BCS-question-bank
python3 tools/package.py
```

The pattern summary in `SKILL.md` between the PATTERN markers is rebuilt too. `references/section-patterns.md` and the
"What the setters really ask" list in `SKILL.md` were written from a full reading of the questions, so review them by hand
when new papers come.

Raise `version` in `.claude-plugin/plugin.json` and in `.claude-plugin/marketplace.json`, so that plugin users get
the update. People who uploaded a zip (claude.ai, Gemini) must upload the new one again.

## Limits

- The bank covers the 10th to the 50th BCS. It holds 182 of the 50th BCS's questions.
- About 2% of the records are picture questions without the picture, reading questions without the passage, or
  questions that BPSC cancelled. The skill flags them and keeps them out of mock tests.
- A suggestion is a probability taken from past papers, not a promise about the next one.
