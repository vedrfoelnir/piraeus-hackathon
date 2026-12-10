# Taste of Piraeus: Knowledge Base

This is the content the WhatsApp agent retrieves from. The agent itself is built separately.
Our job here: **true, short, speakable documents** about local food and the people behind it.

## What goes in

| Folder | One file per | Example |
|---|---|---|
| `content/stories/` | maker, dish or product story (150–300 words) | the family that runs a bakery near the market |
| `content/places/` | business a visitor can walk to | hours, terminal walking time, offer code |
| `content/topics/` | general background | "What is kakavia?", "Greek coffee etiquette" |

Rule: **one subject per file**. Short focused files retrieve far better than one long file.

## Workflow

1. Copy a template from `templates/` into the right `content/` folder.
   File name = the `id`, e.g. `story-bakery-name.md`.
2. Fill in the header fields and write the body.
   - Write the body to be **heard**: short sentences, no tables, no bullet lists, no URLs.
   - Put the subject's name in the first sentence (helps retrieval).
   - If a story mentions another business, list its place id in `related_places`;
     the build adds that place's address, walking time and hours to the story.
   - End stories with one concrete next step ("Ask for…", "It's a 6-minute walk from…").
3. Mark the file `status: verified` only when the facts are checked with the business
   and consent for use is recorded.
4. Run `python3 scripts/build_kb.py`. It checks every file and writes upload-ready
   documents to `kb/dist/`. Files with problems are left out and listed.
5. Hand `kb/dist/` to the agent builder (upload as files in the ElevenLabs Knowledge Base,
   RAG enabled).

## Rules for facts

- No invented facts. If unsure, leave it out. A wrong fact sends a visitor to a closed shop.
- Hours, prices and offers change: each place has `last_verified`. The build warns when it's older than 30 days.
- Allergen info: describe ingredients, never promise "safe for allergies".
- Record where each fact came from (`source`) and that the business agreed (`consent`).

## Who collects what (suggested)

- Market & Bar Manager: interviews with makers, food and drink stories, offer codes.
- Entrepreneur / Brand Manager: tone of voice, editing for speech, consent forms.
- Student: topic files, walking times from each terminal, fact-checking.
- Software Engineer: build script, upload, test questions.

## Tracking

`content/tracker.csv` lists every business we approach and the status of their content.
