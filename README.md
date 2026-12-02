<img src="static/brand/g5_n00b.jpg" width="640" alt="n00bodyToElite — Go from n00b to Elite">

# n00bodyToElite

**From n00b to Elite**

A local learning app for IT foundations, networking, cybersecurity, programming and working with AI. It helps you understand an idea, see it in use, and try it in a different situation.

**Spot → Watch → Apply → Drill → Prove**

## What you can do

- Work through [279 lessons across ten pathways](docs/PATHWAY_CATALOGUE.md). Choose how much explanation and guidance you want.
- Browse lead lessons for all 28 top-level **Security+ SY0-701** objectives and all 53 top-level **CCNA 200-301 v1.1** objectives. Use the maps to plan revision and practise CCNA configuration skills in a separate lab.
- Revisit selected lessons after 48 hours or work through a simulated evidence pack on topics such as least privilege, recovery targets and IPv6 troubleshooting. The app records first answers and reported help separately from lesson completion.
- Keep progress in a local account or use the downloadable field guides. The optional AI tutor needs separate configuration.

Exercises are simulated. The app does not run submitted commands against a shell or target.

See the learner ranks on the dashboard for examples of what progress can look like, from n00b to Elite.

## Quickfire

Choose a Security+, CCNA or custom topic pool and one of five learning levels. A 5, 10, 20, 30 or 60 minute session draws up to one question per minute, depending on the size of the selected pool. Questions are shuffled and your result reflects the questions in that session. Quickfire results are for practice and do not change lesson progress.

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

The app runs locally. The [private staging runbook](docs/PRIVATE_STAGING.md) covers restricted access, account recovery and restoring progress. See the [roadmap](docs/PRODUCT_ROADMAP.md) and [release checklist](docs/RELEASE_READINESS.md) for the remaining hosting, licensing and asset rights checks.
