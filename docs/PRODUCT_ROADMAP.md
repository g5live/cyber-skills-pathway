# Product roadmap

Updated 17 November 2026. Proposed product direction and release criteria; implementation status is recorded separately in [release readiness](RELEASE_READINESS.md). There is no committed public launch date yet.

## Product purpose

Help people build connected technical understanding through relatable examples, useful explanations and changed-scenario practice. The intended outcome is that a learner can recognise a situation, choose an approach, explain the result and use the idea in another context.

Begin with people developing IT/cyber foundations or changing careers, alongside learners who already know some areas and need help connecting new concepts. Test that audience assumption during the pilot. The current personal-study routes are useful seed content; beta onboarding should ask about each learner’s goals rather than assume everyone has the original learner’s gaps.

The experience should stay logical, usable and relatable. Let people choose explanation depth and visual emphasis. Keep unfamiliar-concept support available at every experience level. Validate preferences through use; a polished interface or course completion is not an assessment of professional competence.

## Release sequence

| Stage | Work | Evidence to move forward |
| --- | --- | --- |
| **1. Learning pilot** | Review core explanations; invite a proposed 5–10 learners with differing prior experience; observe onboarding and one full lesson cycle | Learners can find an appropriate start, explain the key distinction and complete a changed example; document where help is needed |
| **2. Hosted beta preparation** | Production deployment, accounts/recovery, data ownership, durable storage, backups/restore, privacy choices and support route | Fresh-install and recovery rehearsals pass; account-isolation/security checks and critical accessibility journeys pass |
| **3. Invited hosted beta** | Limit the initial supported paths; collect consented usability and learning feedback; measure reliability and per-learner costs | Returning learners can retrieve and apply earlier concepts; critical issues are resolved; support and hosting effort are understood |
| **4. Public offering** | Confirm supported audience/scope, pricing hypothesis, terms, licence/provenance, release notes and operating ownership | A reviewed go/no-go decision backed by learning, technical and cost evidence; no unresolved release blockers |

A sensible first supported scope is **Utilising AI, Foundational Skills, Security Basics and Network Basics**, with selected practitioner/web practice. This is a proposal to validate. Keep the later paths clearly labelled as bounded educational content until the necessary depth and subject review support a wider offering.

## Curriculum: expand by purpose and evidence

The catalogue has 279 lessons / 1,395 stage activities. Next investment should deepen the lessons people use and add the missing skills revealed by practice. Treat a new lesson as a small teachable capability, not a target count.

A lesson should include:

- A clear objective, useful prerequisites and the decision the learner should be able to make.
- Plain-English explanation plus accurate technical terminology; relatable examples with their boundaries stated.
- A worked sequence with interpretable output and an explanation of why each step follows.
- Practice, reinforcement and check scenarios that change meaningful facts; plausible distractors with reasons they fail.
- Common misconceptions, relevant primary references, scope/limitations and a content-review date.
- Separate recognition, explanation, assisted work and independent application expectations.

Before publishing a content batch, check correctness, answer ambiguity, prerequisite order, level-appropriate language and examples across all three presentations. Include human review: passing content-schema tests establishes structure, not instructional accuracy. Record an editor/reviewer and version; correct flawed questions while preserving the interpretation of historical attempts.

#### Proposed expansion order

| Area | Next useful depth | Example skill evidence |
| --- | --- | --- |
| Foundations | Small utilities, file/error handling, Git workflows, shell data flow and environment diagnosis | Explain and repair a changed input/error path |
| Networks | Packet-path traces, addressing plans, NAT state, VLAN/route policy and fault isolation | Predict traffic, inspect supplied evidence and justify the next check |
| Security | Identity/cloud boundaries, telemetry choice, incident decisions, recovery and risk | Select the control/evidence source and explain its limitation |
| Web/practitioner | Controlled request comparisons, authorisation checks, minimal proof, reporting and retesting | Build a reproducible finding from a synthetic evidence pack |
| Utilising AI | Brief-writing, context handovers, output verification and workflow evaluation | Improve a flawed brief and verify the resulting artifact against a rubric |
| Later specialist paths | Deeper prerequisite chains, original scenarios and reviewed practical evidence | A bounded independent task with documented scope and assistance |

The first versioned coverage maps link each numbered SY0-701 and CCNA v1.1 objective to a lead lesson. Verify the coverage of subtopics and build version-specific exercises before marketing full exam preparation. Add SY0-801 and CCNA v2.0 separately without replacing the existing maps. Keep professional registration and certification outcomes separate from app activity. Use original questions and permitted assets; do not reproduce provider exam banks.

## Skill understanding and learner evidence

Build a distinct evidence layer alongside activity completion:

1. Record first answers, confidence, assistance and feedback exposure consistently, including a defined policy for Quickfire.
2. Add revisits after a proposed 48–72 hours, using changed scenarios and an explicit “not assessed yet” state.
3. Introduce short explanation and evidence-interpretation tasks with transparent rubrics and sample reasoning. Make clear when evaluation is self-review, deterministic checking, AI-assisted or human-reviewed.
4. Add synthetic log/request/configuration exercises, then isolated hands-on activities only with a separate execution design.
5. Offer a clear skills view showing what was recognised, explained, applied with help and independently transferred. Preserve assessment version and date.

Keep presentation choice separate from proficiency. An experienced learner may want detailed notes for one topic and a concise interface for another. Replace the global completion-based automatic band only when a better per-concept model has evidence behind it.

## Proposed hosted architecture

Retain the Flask application for the first hosted beta so the effort goes into reliability and learning outcomes. Use a production WSGI server behind HTTPS on a managed hosting service. Flask’s development server is unsuitable for production deployment. [Flask deployment guidance](https://flask.palletsprojects.com/en/stable/deploying/)

For a hosted multi-user product, evaluate managed identity and a managed PostgreSQL database. Plan a migration from the current account directory and per-learner SQLite files into explicit user-owned records with versioned migrations. Keep stable concept IDs and verify imported progress and attempts. A managed service does not remove the need to test ownership and recovery.

Choose a provider after comparing deployment support, region/data needs, backup and restore capabilities, operating effort and actual expected usage. Hosting selection, purchasing and deployment are separate implementation decisions. Keep staging and production isolated; store secrets outside source control. Rehearse database restoration and rollback before inviting users. [PostgreSQL backup/restore guidance](https://www.postgresql.org/docs/current/backup.html)

## Accessible personalisation

Use WCAG 2.2 AA as the proposed accessibility target. Check keyboard journeys, focus, labels, errors, contrast, zoom/reflow, mobile layouts and assistive technology. Test both themes and all experience bands with real learners. Handwritten accents must remain supplementary to essential information. [W3C quick reference](https://www.w3.org/WAI/WCAG22/quickref/)

Add independent controls for annotation density/texture and reading comfort so a person can retain detailed explanations with a quieter layout. Include touch/tablet testing and non-colour progress cues. Describe actual tested support rather than claiming that three visual bands establish accessibility or match fixed learning types.

## Optional tutor and operating costs

Keep the core learning product useful without live AI. Before offering the tutor to beta users, verify configured models end-to-end and evaluate accuracy/helpfulness on representative lesson questions, ambiguity and failure cases. It should support learning without silently awarding mastery or fabricating execution.

Add authenticated per-user quotas, server-side rate limits, request/output bounds, spend monitoring and a clear unavailable-state. The current session-based delay is not a product-wide usage limit. State what is sent, why it is sent and the relevant retention choices. Verify provider failures without losing learner work.

Measure hosting, database/backups, identity, email, tutor usage, payment processing if introduced, and human support/content-review effort. Compare these costs with actual active learners and sessions before setting a paid-plan promise. Explore a free core and optional paid capabilities as hypotheses; validate willingness to pay and learning usefulness before committing to pricing.

## Beta evaluation

Track a small, consented set of measures:

| Question | Evidence |
| --- | --- |
| Can someone start appropriately? | Observed onboarding, chosen route and points of confusion |
| Does the explanation help? | Learner explanation of the mechanism and a changed scenario |
| Does learning persist? | Delayed unassisted performance with confidence and help recorded |
| Is the product usable? | Task completion and learner feedback across device/access needs |
| Will people return? | Return sessions and stated reasons, interpreted alongside actual learning |
| Can it be supported? | Failures, support effort and measured cost per active learner/session |

Agree pilot success thresholds before reviewing the results. Completion rate and time spent alone do not establish skill development. Avoid collecting sensitive personal details that are unnecessary for these questions.

## Immediate next work

1. Select a small core lesson set and run an editorial/answer-quality review with independent subject input.
2. Prepare an observed pilot script and consent/feedback approach; select representative learners without contacting anyone automatically.
3. Evaluate the implemented delayed recall and skills-evidence journey with learners before expanding it.
4. Rehearse the private WSGI staging setup and prototype managed identity and storage migration before hosted beta.
5. Run the release-readiness checks and an invited beta before choosing a public date.
