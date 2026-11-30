# Bhoomi Saathi

**A voice-first growing advisor for India.** Farmers, home gardeners, permaculture growers and Miyawaki forest makers speak to it in Telugu, Hindi or English. It **asks before it answers**: it works out what the advice depends on, fills what it can from local data (district, soil, rainfall, season, live weather), asks only for what is missing (three questions at most), confirms in one line, and then answers by voice from a curated knowledge base.

## Run it (one command, no keys needed)

```bash
docker compose up --build
```

Open **http://localhost:8000** in Chrome or Edge (they have built-in speech recognition for `te-IN`, `hi-IN` and `en-IN`). The expert review screen is at **http://localhost:8000/review**.

No secret keys are required. Optional keys only switch on extras. Without them the app shows a "key not set" note and keeps working:

| Variable | With the key | Without the key |
| --- | --- | --- |
| `WISPR_API_KEY` | Speech-to-text by [Wispr Flow](https://api-docs.wisprflow.ai/rest_api_transcribe), called from the server | Browser's built-in speech recognition is used |
| `SMS_API_KEY` | SMS recap is sent | Recap is shown on screen and logged in the outbox |

### Adding your Wispr Flow key (kept secret)

```bash
cp .env.example .env      # then put your key after WISPR_API_KEY=
docker compose up --build
```

`.env` is in `.gitignore` and `.dockerignore`, so the key is never committed or baked into an image. Docker Compose passes it to the server as an environment variable. The browser never sees it: it records 16 kHz mono WAV (`static/recorder.js`) and posts it to `/api/transcribe`, and the server (`app/stt.py`) calls Wispr Flow with the key. Local farm words from the glossary (mirapa, మిరప, mirchi…) are sent as Wispr's `dictionary_context` so crop and pest names are spelled the way callers say them. If Wispr can't be reached mid-call, the call carries on with the browser's speech recognition.

Weather comes from [Open-Meteo](https://open-meteo.com/), which needs no key. If there is no internet, the assistant says it could not get the forecast and still answers.

### Without Docker

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
python -m pytest -q tests
```

## Try these calls

| Language | District | Say | What happens |
| --- | --- | --- | --- |
| Telugu | Guntur | "Naa mirapa aakulu mudatha vastunnayi, em spray cheyyali?" | Already knows crop and symptom, so it asks only about insects and organic preference, confirms, then gives three steps timed to the rain forecast |
| Hindi | Papum Pare | "हम स्कूल में मियावाकी जंगल लगाना चाहते हैं" | Asks land size and who will water; skips slope if you mention it; gives a sapling count, contour-bund advice for hills, and native species in four layers |
| English | Gurugram | "My tomato leaves are turning yellow" | Skips the insects question because it would not change the advice |
| Any | Any | "repeat", "slower", "speak in Hindi", "talk to a person" | Works at any point in the call |

## How the conversation works

1. **Greet** in the district's language; returning callers are greeted by name with their crop remembered (only with consent).
2. **Listen** to the whole problem.
3. **Classify the need**: crop problem, Miyawaki forest, what to sow now, or home garden.
4. **Build a checklist** of facts the advice depends on (`app/engine.py`, `CHECKLISTS`).
5. **Fill from data first**: district, soil, rainfall, terrain, season and forecast. It never asks what it already knows.
6. **Ask only for the gaps**, most important first, at most three, skipping questions whose answer would not change the advice.
7. **Confirm in one line**: "So: chilli, leaves curling, small white insects, organic. Right?"
8. **Answer** from `data/knowledge.json`: what it most likely is, up to three steps, when to do them given the rain forecast, and what to watch for.
9. **Offer** to repeat or send an SMS.
10. **Ask consent** to remember the caller, and schedule a check-in after about a week.

The right-hand panel shows the checklist filling up, with each fact tagged *you said*, *local data* or *your profile*.

## Built for real speech

- **Speech engine**: Wispr Flow when `WISPR_API_KEY` is set; the recorder uses the browser's echo cancellation and noise suppression, ends the turn after a 1.5-second pause, and gives up after 8 seconds of silence. Wispr returns no confidence score, so an empty transcript is treated as noise.
- **Noise and weak audio**: below 45% speech confidence it asks the caller to repeat; on the second miss it asks them to move closer or away from the noise. It never acts on a transcript it doesn't trust.
- **Misheard key words**: below 70% confidence, an unrecognised crop name is read back as a choice ("Did you say chilli or tomato?").
- **Dialects and mixed languages**: `data/glossary.json` maps local and romanised words (mirapa, మిరప, mirchi, मिर्च) to standard terms, so Telugu-English or Hindi-English speech works.
- **Language switching**: if the caller switches script mid-call, replies follow; "speak in Telugu" works any time.
- **Barge-in**: tapping while it speaks stops it and listens. Silence gets one patient retry before a gentle re-prompt.
- **Safety**: pesticide poisoning stops the flow and tells the caller to call 108. Doses are never invented: steps point to the label or the local agriculture officer until an agronomist fills them in.
- **Honest limits**: with no matching knowledge entry it says so and hands over to the district Krishi Vigyan Kendra.

## Expert review and pilot metrics

`/review` lists every call with its transcript, speech confidence, checklist, knowledge entry and questions asked. Experts rate the advice (correct, partly, wrong) and mark unnecessary questions. `/api/stats` reports answered calls, average questions per call, share rated correct, and calls handed to an expert. These are the "how would we know it works" numbers for a pilot.

## Project layout

```
app/
  main.py       FastAPI routes and static files
  engine.py     ask-before-answer state machine
  nlu.py        language detection, glossary matching, commands, land size, crop read-back
  knowledge.py  knowledge base, districts, cropping season
  stt.py        Wispr Flow speech-to-text (server-side key)
  weather.py    Open-Meteo rain outlook with offline fallback
  store.py      SQLite: calls, turns, profiles, reviews, SMS outbox, stats
  i18n.py       spoken phrases in English, Hindi and Telugu
data/           regions, glossary, knowledge base (seed data, to be expert-verified)
static/         call screen and expert review screen
tests/          conversation tests (pytest)
```

## Limits of this prototype

- Seed data covers six districts and five crop problems. Soil, species lists and advice are illustrative and **must be verified** by a state agricultural university or Krishi Vigyan Kendra before real use.
- Hindi and Telugu phrases are drafts for native-speaker review.
- Voice runs in the browser. A phone (IVR) line would reuse the same `/api/transcribe` and `/api/call/*` endpoints behind a telephony provider.
- Wispr Flow's docs don't list supported languages; the app requests `hi`, `te` or `en` (ISO 639-1). Confirm Hindi and Telugu accuracy with Wispr before a pilot.
