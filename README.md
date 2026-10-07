![G5LIVE — Build · Understand · Apply](assets/brand/g5live.svg)

# Cyber Skills Pathway

A personal learning app I'm building to connect Linux, Python, networking and security knowledge. The aim is to understand a concept, practise it and explain how it applies in a different situation.

**Build · Understand · Apply.** Progress records what I've worked through; independent understanding needs further practice and recall.

## Run locally

Use Python 3.10+ from this project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cyber-skills-path.py
```

Open [the local app](http://127.0.0.1:5000). In PyCharm, select the project's virtual environment and run `cyber-skills-path.py`.

## What works today

- Nine topic pages, from foundations to introductory offensive-security areas.
- **32 starter concepts and 160 learning activities**, including simulated SSRF/XSS recognition.
- Five stages: **Learn → Observe → Practise → Reinforce → Check**.
- A chosen starting point or a short placement check, with recommendations the learner can change.
- Worked examples, answer explanations and links to further reading.
- Saved local progress and starter Security+/CCNA relevance pages.
- Quickfire Reinforcement across all nine topics, with five learning modes and 5, 10, 20, 30 or 60-minute sessions.

The topics are Foundational Skills, Security Basics, Network Basics, Security Practitioner, Junior Pentester, Registered Pentester, Offensive Security, Red Team Ops and Exploit Developer. Later areas contain introductory material; complete specialist courses remain future work.

## Use it

Choose a topic, work through a concept and complete its checks. Earlier knowledge returns in later examples: file handling supports Python tools, networking supports investigation, and permissions support security decisions.

Use Quickfire for a short recap. Quickfire sessions do not advance saved lesson progress. The original command exercises remain archived in the data files.

## Understand the progress

Dashboard percentages count completed activities, including shared concepts across topics. Adding lessons can lower a percentage without removing completed work.

The placement check is a small starting-point sample. Activity completion and same-session checks do not prove retained skill or exam readiness. Security+/CCNA links are provisional references, not complete syllabus coverage. Topic names do not award certification, registration or professional qualifications.

Answers are checked against supported responses. Submissions are never executed; there is no live shell, attack box or target interaction.

## Local storage

Progress is stored in `progress.sqlite3` for **one learner**, shared by browsers using the app. Keep it local; accounts and multi-user separation are not implemented.

Optional settings: `PROGRESS_DB` chooses another database path, `SECRET_KEY` keeps a stable browser-session secret, and `FLASK_DEBUG=1` enables development debugging. Without a configured secret, one is generated at startup.

## Next steps

- Deepen connected Linux/Python, Security+ and CCNA exercises.
- Record attempts, hints and assistance; add delayed recall checks.
- Improve navigation and detailed skills pages for all nine topics.
- Add versioned certification mappings and clearer gaps/next practice.
- Review isolated practice environments later, separately from the learning app.

## Development and tests

```bash
python -m unittest discover -s tests -v
```

`data/learning.json` holds lessons; `core/learning.py` handles progress; routes and templates provide the interface. Tests check learning, progress and Quickfire behaviour.

Part of the G5LIVE app family. See the [brand guide](assets/brand/BRAND.md) and [release-readiness notes](docs/RELEASE_READINESS.md).
