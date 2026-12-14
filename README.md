# Team Design Session: experiment code package

Virginia Tech ISE study on LLM mediators in engineering design teams
(Amr Elamin, Inan Hashem; advisor Dr. Eric Brubaker).

Students join on their phones, are put into teams of 3 engineers (Mechanical, Manufacturing,
Human Factors), and choose features for a low-cost home blood-pressure and blood-oxygen monitor
under a $57 budget. Each person holds private test findings (a hidden-profile task). Each team works
under one of four deliberation types. In three of them an AI Mediator runs on Virginia Tech's ARC
LLM service. A researcher runs the whole session from an admin page on a laptop.

This package is the revised version after the Dec 10, 2026 pilot (branch `pilot-fixes`).

---

## 1. What is in the package

| Folder or file | What it is |
|---|---|
| `team_session/` | **The real app.** One Python server runs the whole class and saves every action to SQLite. Use this for the experiment. |
| `team_session/start_class.bat` | Windows: double-click to set up (first run) and start the server. |
| `team_session/CLASS_DAY_WINDOWS.md` | Short Windows guide and lecture-day checklist. |
| `team_session/.env.example` | Settings template. Copy to `.env` and add the ARC key. `.env` is never shared or committed. |
| `team_session/config/study.json` | Study settings: timers, reason length, incentive line, summary view, role key features, brief questions, post-study survey. |
| `team_session/server/` | Server code (see section 9). |
| `team_session/tests/arc_test.py` | Checks the ARC Mediator code against a fake ARC. Needs no key, network or extra packages. |
| `team_session/ARC_LLM.md` | ARC limits, speed, error codes and how the app matches Inan's simulation. |
| `team_session/DATA_LOGGED.md` | Every field the app records, and what it never records. |
| `team_session/analysis/points_from_findings.py` | Re-scores points from exported CSVs after human coding. |
| `prototype/index.html` | Single-file, single-device copy with simulated teammates. For demos and play-testing only. It cannot run a class. |
| `Pilot_Kit/` | Paper materials from the October pilot (role cards, directions, facilitator guide, sheets). |
| `CLAUDE.md` | Notes for anyone (or any AI assistant) editing the code. |

Not included on purpose: `.env` (holds the ARC key), `team_session/data/` (session databases and
participant data) and `.venv/` (made on each computer).

## 2. The four deliberation types

| Type (code name) | Mediator | How it runs | Team decision |
|---|---|---|---|
| Caucus (`caucus`) | AI | Each person writes privately to the Mediator. It drafts a decision; everyone gives private feedback; it writes the final decision. | Mediator |
| Guided discussion (`facilitated`) | AI | Team chat. Each round the Mediator asks one question to bring out unshared information. | Mediator |
| Summary only (`summary_only`) | AI | Team chat. After each round the Mediator posts a neutral recap and a summary board. | Features 2 of 3 people pick in the last round |
| Unmediated (`unmediated`) | None | Team chat, no Mediator. | Features 2 of 3 people pick in the last round |

Teams are given types in rotation when teams are formed. Admin > Setup chooses which types are used.

## 3. What a student does

1. Opens the class address or scans the QR code, types the class code (default `SD26`). No names
   or accounts.
2. Answers the consent question. People who say no still do the activity, in teams of their own,
   and their data stays out of the `consenting_only` exports.
3. Reads their role card (5 min) and answers short check questions. "I'm ready" unlocks only after
   the questions are answered.
4. Round 1 (6 min) and Round 2 (3 min by default, editable; see section 6): picks features and writes a reason (at least 10 characters).
   They can edit their post until the round closes.
5. Final decision (1 min): agrees or disagrees with the team's decision, with a reason.
6. Survey (4 min), including the post-study questions.

About 19 minutes of timed steps, plus joining and team forming. All times are in `config/study.json`
and can be changed for one session in Admin > Setup.

## 4. Requirements

- A laptop (Windows, macOS or Linux) with **Python 3.11 or newer**.
- Packages in `team_session/requirements.txt`: `fastapi`, `uvicorn[standard]`, `openai`
  (installed automatically by `start_class.bat`, or by `pip install -r requirements.txt`).
- For the real AI Mediator: a **VT ARC API key** and the laptop on the **VT network or VT VPN**.
  ARC refuses requests from anywhere else.
- Students' phones must be able to reach the laptop over the room's Wi-Fi (test this in the room).

## 5. Install and start

### Windows (recommended path for class)

1. Get the code: unzip this package, or with git:
   `git clone https://github.com/amroe64/design_deliberation_app`, then
   `git checkout pilot-fixes`. Keep it outside OneDrive, or pause OneDrive sync during class.
2. Install Python 3.11+ from python.org and tick **Add python.exe to PATH**.
3. In `team_session`, copy `.env.example` to `.env` and put the ARC key after `ARC_API_KEY=`.
4. Double-click `team_session\start_class.bat`. The first run makes `.venv` and installs the
   packages (about a minute). Allow Python through Windows Firewall on **private and public** networks.
5. The window prints the laptop's address. Keep the window open for the whole session.

### macOS or Linux

```bash
cd team_session
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # then add ARC_API_KEY
uvicorn server.app:app --host 0.0.0.0 --port 8000
```

### Addresses

| Who | Address |
|---|---|
| Students | `http://<laptop address>:8000/` or the QR code on the projector view |
| Researcher | `http://localhost:8000/admin` (PIN `1234` unless `ADMIN_PIN` is set in `.env`) |
| Projector | Admin > Live session > Projector > Open projector view |

Find the laptop address: Windows `ipconfig` (IPv4 Address), Mac `ipconfig getifaddr en0`.

## 6. Settings

### `.env` (one per laptop, never shared)

| Setting | Default | What it does |
|---|---|---|
| `MEDIATOR` | `llm` in the template | `llm` = real model on ARC. `standin` = fixed rules, no AI (for testing). |
| `ARC_API_BASE` | `https://llm-api.arc.vt.edu/api/v1` | ARC's OpenAI-compatible endpoint. |
| `ARC_API_KEY` | empty | Personal key from llm.arc.vt.edu > Settings > Account > API keys. |
| `MEDIATOR_MODEL` | `gpt-oss-120b-thinking-low` | Starting model (same as the simulation). Can be changed in Admin > Setup before teams form. |
| `AI_TIMEOUT` | `180` | Seconds a whole Mediator turn may take before the stand-in answers. |
| `AI_CONCURRENCY` | `8` | Mediator turns at once. ARC allows 10 per key, so use the key for nothing else during class. |
| `ADMIN_PIN` | `1234` | Admin page PIN. Change it for real sessions. |
| `MEDIATOR_MAX_TOKENS`, `MEDIATOR_REQUEST_TIMEOUT`, `MEDIATOR_TEMPERATURE`, `MEDIATOR_REASONING` | unset | Overrides for every model. Leave unset to use the per-model table in `server/mediator.py`. |

### `config/study.json` (shared, part of the study design)

| Key | Current value | Meaning |
|---|---|---|
| `timers` | card 5, round1 6, round 3, final 1, survey 4 (minutes) | `round` is Round 2 and later. All of these can also be changed for one session in Admin > Setup > Step timers, before or during class. **Later rounds** sets one time for Round 2 and every round after it; **Save timers** applies it right away, even after teams are formed. Timers remind students but never cut them off. |
| `reason_min_chars` | 10 | Shortest reason a student can send. |
| `show_incentive_message` | `false` | Incentive line stays off (no team is scored or rewarded during the session). |
| `summary_view` | `board` | Summary-only teams get the summary board with each recap. |
| `role_key_features` | ME F01 F03 F04 F11; MF F02 F06 F10 F12; HF F05 F07 F08 F09 | Features tagged "Key for your role". **To be confirmed.** |
| `feature_types`, `fact_notes`, `comprehension`, `post_study` | see file | Feature labels, notes under each private finding, brief check questions, post-study survey. |

Restart the server after editing `study.json`. If you change it, copy the change into the `STUDY`
block in `prototype/index.html` so the two versions stay the same.

## 7. ARC integration (the AI Mediator)

**How it works.** When all 3 teammates have posted in a round, the server sends one Mediator turn
to ARC through the OpenAI-compatible API (`server/mediator.py`, class `LLM`). The key stays on the
laptop and is never sent to phones.

- **Model settings** match Inan's simulation (A-v2.1): `gpt-oss-120b-thinking-low`, 2,400 output
  tokens, temperature 0.7, reasoning set by the model name.
- **Memory:** a rolling 16-message history per team, so the Mediator remembers earlier rounds and
  repairs see the reply they fix.
- **Bundles:** caucus drafts and finals must end with JSON like `{"bundle": ["F01", "F05"]}`.
  A missing, invalid or over-budget bundle gets up to 2 repair re-asks.
- **Retries:** up to 4 tries per request. Busy errors (429, 502, 503) wait 1, 2, 4 s. ARC's
  "backend read timeout" waits 15, 30, 45 s. A missing model or a bad key stops at once.
- **Fallback:** if a turn fails or runs past `AI_TIMEOUT`, the rule-based stand-in answers so the
  team can keep going. The turn is marked `timeout`, `network` or `model`, and the team gets
  `mediator_fallbacks > 0` in `results.csv`. Exclude those teams from the primary analysis.
- **Records:** every request (prompt, reply, reasoning, model, `finish_reason`, tokens, time,
  error) goes to Results > AI calls CSV.

**Pre-class check.** Admin > AI status > **Test the AI** lists ARC's models and sends one short
request. Green = model listed and a reply came back. It does not retry, so if it shows a busy error
(429), press it again. Admin > Setup > Mediator can **Test this model** or **Use this model**; the
choice locks once teams are formed.

**Checking the code without ARC.** From `team_session`:

```bash
python tests/arc_test.py all
```

This runs a full 12-student session (4 teams, all four types) with `MEDIATOR=llm` against a fake ARC
in six situations: normal replies, busy errors and gateway timeouts (retried, no fallback),
over-budget bundles and empty replies (repaired), a removed model and an off-VPN refusal (stand-in
answers, turns marked `network`, the session still finishes). All six passed on Dec 14, 2026.

**Not yet checked:** the real ARC endpoint with a real key. Do that on the VT network or VPN with
Test the AI, then a practice run (section 8).

**Speed.** ARC's shared API has ranged from about 8 s to about 2 minutes per call. With 25 mediated
teams, slow ARC means long waits or many stand-in turns. Run a practice session at the same weekday
and hour as class and read the AI status tab. See `ARC_LLM.md` for limits and options (Open
OnDemand or a vLLM job give a dedicated model).

## 8. Running a session (short version)

The full step-by-step procedure for researchers is in the separate **Experiment Procedure** document.

1. Start the server (section 5). Admin > AI status > Test the AI.
2. Admin > Setup: class code, rounds, deliberation types, timers. **Hide types for class.**
3. Put the projector view on the big screen. Students join and answer consent.
4. **Form teams.** Watch Live session and Watch players. Answer "Need help" requests.
5. When all teams finish: Saved sessions > **Save as a folder**, then Results & data > Download data.
   Copy `team_session/data/` to approved storage.

**Practice run:** Admin > Live session > Full simulation (or "Start a practice run" in the welcome
guide). Add simulated students (try 100), pick a speed, press Run. Simulated data is marked
`bot=1` everywhere. Press **Start a new session** before a real class so practice data never mixes
with real data.

## 9. Code map

| File | What it does |
|---|---|
| `server/app.py` | Web server: pages, API, WebSockets, downloads. Loads `.env`. |
| `server/game.py` | The session: lobby, consent, teams, rounds, Mediator calls and fallback, activity log. |
| `server/mediator.py` | Stand-in Mediator and the ARC (`LLM`) Mediator. |
| `server/rules.py` | Parsing, stand-in rules, majority vote, scoring, summary board. |
| `server/content.py` | Task content: features, roles, findings, survey items; reads `config/study.json`. |
| `server/db.py` | SQLite tables and writes. |
| `server/students.py` | Personas for simulated students. |
| `server/static/` | Student and admin screens (plain JavaScript). |

## 10. Data

- Everything is written to `team_session/data/session.sqlite3` the moment it happens.
- No names, emails, student IDs or IP addresses are collected. Each row has a session ID and a
  participant ID.
- Saved sessions (`data/saved/<date>_<name>/`) hold `consenting_only/` and `everyone/` CSV and
  JSON files, a frozen copy of every admin screen, and a README.
- Main files: `results.csv` (one row per team, with `mediator_fallbacks`), messages, facts,
  participants, all events, `ai_calls.csv`, `all.json`.
- Field-by-field list: `team_session/DATA_LOGGED.md`.
- Store and delete data as the IRB protocol says. Student messages sent to the Mediator are
  processed and logged by VT ARC.

## 11. Changes since the Dec 10 pilot

- Study settings moved into `config/study.json` (timers, reason length, incentive, summary view,
  role key features, brief questions, post-study survey). Round 2 and later default to 3 minutes and can be changed in Admin > Setup > Step timers before each round starts.
- Brief check questions before "I'm ready", with feedback on wrong answers.
- Students can edit their post until the round closes; versions are kept and an "edited" mark shows.
- Summary-only teams get a summary board (support and concerns per feature) with each recap.
- Reasons required: sending a post (10+ characters) and agreeing or disagreeing with the final.
- Post-study survey (how it went, about you, optional open question), by condition.
- Feature types and "Key for your role" tags; notes under private findings; feature image slots
  (`server/static/assets/features/`).
- Incentive line available but off.
- Windows start script and class-day guide; fake-ARC test; this README.
- The same changes are in `prototype/index.html`.

## 12. Open items before running with real students

- **IRB approval** before any real data is collected.
- **Mediator question prompt (Guided discussion):** the app now adds "Ask only about the 12 features
  in the shared table (F01 to F12) and what members have said. Do not ask about any other feature,
  part or topic." (applied Dec 14). The simulation's prompt in knapsack_gabm/mediators.py does not
  have this line yet, so tell Inan or add it there too so the two match.
- **Role key features** in `study.json` need confirming.
- **Rounds:** the app defaults to 2; the pre-registration and the simulation use 3.
- Other differences from the simulation are listed in `ARC_LLM.md` (items 4 to 7).
- Real ARC and real phones in the lecture hall are untested.
