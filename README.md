<img src="assets/brand/g5live.svg" width="480" alt="G5LIVE — Build · Understand · Apply">

# Cyber Skills Pathway

A local learning app for IT foundations, networking, cybersecurity, programming and working with AI. It helps you understand an idea, see it in use, and try it in a different situation.

**Learn → Observe → Practise → Reinforce → Check**

## What you can do

- Work through [279 lessons across ten pathways](docs/PATHWAY_CATALOGUE.md). Choose how much explanation and guidance you want.
- Browse a lead lesson for each numbered **Security+ SY0-701** and **CCNA v1.1** objective. These maps show where to study; they do not predict exam readiness.
- Revisit selected lessons after 48 hours or work through a simulated evidence pack. The app records first answers and reported help separately from lesson completion.
- Keep progress in a local account, try Quickfire practice, or use the downloadable field guides. The optional AI tutor needs separate configuration.

Exercises are simulated. The app does not run submitted commands against a shell or target.

## Run it locally

From the project folder, with Python 3.10 or newer:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cyber-skills-path.py
```

Open [the local dashboard](http://127.0.0.1:5000). In PyCharm, select the Python interpreter in this project's `.venv`. See [local setup](docs/LOCAL_SETUP.md) for storage, tutor configuration and testing.

## Current stage

The app runs locally. There is a [private staging setup](docs/PRIVATE_STAGING.md) for rehearsing account recovery and restoring progress, but no public hosted service yet. The [roadmap](docs/PRODUCT_ROADMAP.md) and [release checklist](docs/RELEASE_READINESS.md) describe what comes next.
