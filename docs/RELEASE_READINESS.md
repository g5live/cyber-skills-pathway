# Release readiness

Reviewed 17 November 2026. Current implementation is a local prototype being prepared for a product launch. The [product roadmap](PRODUCT_ROADMAP.md) owns the proposed sequence and curriculum direction.

## Current evidence

| Area | Present state |
| --- | --- |
| Curriculum | 279 lessons / 1,395 stage activities across ten paths; structure and flows tested; independent editorial/subject review outstanding |
| Learning experience | Three presentation bands, standard-font reading text, notebook accents, light/dark themes and focused routes |
| Accounts | Per-account SQLite progress, learner export and operator recovery that revokes sessions; private single-instance staging prepared, no hosted rollout |
| Practice evidence | 12 delayed recall items with first-attempt evidence and six simulated evidence packs; reasoning is self-reviewed |
| Tutor | Optional server-side integration and mocked success/failure checks; live provider validation and product-wide quotas outstanding |
| Verification | Automated route, content, ownership and restore checks; independent curriculum review and browser accessibility checks remain open |

See the [private staging and recovery runbook](PRIVATE_STAGING.md) for the supported rehearsal setup.

## Before an invited hosted beta

- [ ] Review the initially supported lessons for correctness, ambiguity, realistic distractors, relatable explanation and primary references; retain lesson/question versions.
- [ ] Test onboarding with representative learners, including direct entry with prior knowledge and detailed help for unfamiliar concepts.
- [ ] Complete browser, keyboard, screen-reader, mobile/tablet, zoom/reflow and contrast checks across themes/bands; record results against the proposed WCAG 2.2 AA target.
- [ ] Use a production WSGI deployment behind HTTPS, with debug disabled, stable secret management and tested staging/production separation.
- [ ] Provide dependable sign-in, recovery and account ownership; review every state-changing route, CSRF protection, session/cookie controls, input validation and access boundary.
- [ ] Add server-side authentication and tutor abuse/rate controls; the existing local/session controls are not sufficient evidence for a public service.
- [ ] Implement durable multi-user storage, migrations, progress import/export/deletion and a tested backup/restore process.
- [ ] Define privacy/data handling, necessary notices, support contact and incident/vulnerability reporting; review requirements for the chosen audience and jurisdiction before launch.
- [ ] Review dependencies, fonts, logo, legacy PDF/tutorial provenance and project/content licensing before redistribution or commercial use. Bundled font licence files are present; that is not a complete rights review for all materials.
- [ ] Set up CI for meaningful route/content/ownership regressions and a clean-install rehearsal on the supported environment.
- [ ] Test optional tutor behaviour with a live configured model, explicit sharing, unavailable-state, per-user quotas and measured spending limits; otherwise keep it unavailable in the beta offering.

Use an appropriate versioned [OWASP ASVS](https://owasp.org/www-project-application-security-verification-standard/) requirement set to structure the application security review. These are release criteria, not claims that an audit or compliance certification has been completed.

## Before a public offering

- [ ] Complete the invited beta and review learning-transfer, usability, support and cost evidence against agreed thresholds.
- [ ] Confirm supported pathways, audience and limitations; keep later specialist content accurately scoped.
- [ ] Choose the product licence and commercial terms, supported hosting/data region, operating ownership and proposed pricing based on measured usage.
- [ ] Prepare release notes, help/recovery guidance, service-status/support routes and usable download assets.
- [ ] Resolve critical defects, rehearse rollback/recovery and make a documented go/no-go decision.

All exercises currently remain simulated. Live command execution and attack-box integration require a separate isolated design and review; they are outside the current hosted-beta baseline.
