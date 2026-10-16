![G5LIVE — Build · Understand · Apply](assets/brand/g5live.svg)

# Cyber Skills Pathway

**Relatable learning. Practical understanding. Skills that connect.**

I’m building Cyber Skills Pathway to make technical learning easier to relate to, work through and put into practice. It brings IT foundations, coding, networking, cybersecurity and utilising AI into one personal learning workspace.

The aim is to move from **“I’ve seen this before”** towards **“I recognise the situation, understand what matters, can choose an approach and explain the result.”**

**Build · Understand · Apply.**

## Why relatability matters here

A definition becomes more useful when you can connect it to something familiar. Lessons combine plain English, practical examples, visible action sequences and the formal terminology you will meet in courses, exams and work. Analogies include their limits, so the familiar example helps explain the real mechanism.

The experience grows with the learner:

| Experience | How the learning feels |
| --- | --- |
| **Finding my feet** | More explanation, worked examples, handwritten reminders and space to follow the method: “I need to write this down.” |
| **Building confidence** | More purposeful annotations and connections: “I need to keep the core information.” |
| **Working professionally** | Precise language, concise takeaways and application: “That is useful because it lets me do this.” |

Learners can choose the support that helps them, including when an experienced person meets a completely new concept. Essential reading stays in a standard font; handwriting and texture support orientation and emphasis. Plain-English help, light/dark themes and a clear route through each concept remain available.

These are adjustable presentation preferences. Automatic selection currently follows completed activities; it is a simple heuristic rather than a validated measure of proficiency or a fixed classification of someone’s learning style.

## Learn it, use it, return to it

**Learn → Observe → Practise → Reinforce → Check**

Work through an explanation, trace an example, then apply the idea to changed scenarios. Feedback explains the distinction being tested and the common trap. During lesson practice, learners can record confidence, help used and their reasoning.

The dashboard recommends up to **three next concepts**. Four focused routes bring together Security+ mechanism gaps, CCNA decisions, web-lab reasoning and Python/Go/crypto project understanding. Learners can enter those routes directly and revisit preparation when needed.

Completion records learning activity. Retained understanding needs later, unfamiliar application; automated delayed recall and practical skill verification are planned. Current checks use supported answers, and written reflections are not automatically graded.

## Available today

**175 lessons / 875 learning activities**, with a full [lesson index](docs/PATHWAY_CATALOGUE.md):

| Pathway | Lessons |
| --- | ---: |
| Utilising AI | 10 |
| Foundational Skills | 25 |
| Security Basics | 25 |
| Network Basics | 25 |
| Security Practitioner | 30 |
| Junior Pentester | 30 |
| Registered Pentester | 10 |
| Offensive Security | 10 |
| Red Team Ops | 5 |
| Exploit Developer | 5 |

The app includes local accounts with individual progress/preferences, Quickfire sessions, recent lesson-attempt records, five downloadable/printable field guides, and an optional AI tutor. The AI lessons work without the tutor. Tutor replies need a configured API key/model; live provider behaviour still needs verification.

Pathway bars count owned lesson activities. Shared references are shown separately. Content growth can change percentages while preserving completed work. Certificate links are provisional; the pathway names describe learning areas and do not award qualifications or registration. Exercises are simulated: submitted commands are never executed against a shell or target.

## Working towards a product launch

The intention is to launch a useful learning product in the near future, starting with a small invited beta. The next step is to test whether people can find an appropriate starting point, understand the explanations and apply the concepts independently.

The [product roadmap](docs/PRODUCT_ROADMAP.md) sets out the proposed route:

1. Review the core lessons with learners and improve explanations, question quality and accessibility.
2. Add delayed recall, richer practical exercises and clearer evidence of skill understanding.
3. Prepare hosted accounts, durable progress, recovery, privacy controls and a supported deployment.
4. Run an invited beta, measure learning usefulness and operating costs, then decide the public offering.

Further lessons and skills will follow observed gaps, useful prerequisites and real application. Each addition needs a clear learning purpose, relatable example, valid explanation and a way to check transfer. The first release will have an explicit supported scope; later specialist paths will develop with subject review and learner evidence.

**Current status:** local development prototype. Hosted sign-in, cross-device progress, password recovery, operational support and public-release checks remain launch work. See [release readiness](docs/RELEASE_READINESS.md).

## Try it locally

Use Python 3.10+ from this directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cyber-skills-path.py
```

Open [the local dashboard](http://127.0.0.1:5000). In PyCharm, select this project’s virtual environment and run `cyber-skills-path.py`.

[Local setup](docs/LOCAL_SETUP.md) covers storage, backups, tutor configuration and tests. [The brand guide](assets/brand/BRAND.md) documents the shared G5LIVE identity.
