# Experience update — 16 October 2026

## Learner behaviour

Three experience bands control guidance and layout. The five-stage concept cycle remains intact. Automatic presentation follows completed cycles; a manual choice overrides it until switched back to automatic. This intentionally does not equate an introductory library with professional competence.

The dashboard ends with at most three eligible next steps. Interrupted concepts stay visible even if the learner started them ahead of prerequisites. Topic pages remain the full catalogue.

Accounts isolate data using randomly generated account IDs, hashed passwords and account-specific SQLite files. Original guest data is retained. The selected presentation and theme follow the account within this installation; there is no cross-device sync yet.

The optional tutor is server-side, opt-in per request and cannot execute tools or award completion. The owner configures both key and model; no live provider connection was tested without those settings.

## Content and artwork

Six original Human + AI concepts cover brief-writing, context, verification, tool authority, useful applications and evaluation. Official prompting and API references informed the implementation; examples and checks are original.

The user-supplied G5 artwork is reused unchanged; its existing four colour bands fit the requested direction. A shared embedded-image SVG banner and brand guide support other app-family READMEs. New HTML field guides are compact branded editions. Existing detailed PDFs remain legacy references, not silently rewritten or represented as newly typeset.

## Validation boundaries

Automated checks cover every concept cycle, prerequisite recommendations, automatic/manual styles, account isolation and login, download handling, input tokens, and mocked tutor success/failure and HTTP payloads. Browser visual testing was unavailable because the installed browser runtime references a missing service module. No production deployment or remote Git push is part of this local update.

## Notebook typography refinement

On 16 October, extended the personal learning-portal style through every workflow, including the previously standalone Quickfire results. Beginner margin notes use Snake/Caveat with restrained paper grain, notebook ruling, imperfect circles and underlines; intermediate uses Architects Daughter/Permanent Marker with a sparse dot grid; pro retains short application takeaways with precise system typography. No essential question or command uses decorative handwriting. New/default learners start in Finding my feet; returning preferences remain intact.

Font binaries and their original licences are bundled in static/fonts. Bristol is a stylistic reference rather than a bundled font. Downloadable guides embed the same fonts to remain self-contained. Background texture is generated in CSS/SVG, reflows on mobile and is removed for print.

Validation: 29 automated tests; 13 page types rendered in all three presentation bands (39 responses), plus all four font endpoints. Browser visual inspection remains unavailable due to the previously reported installed browser-service mismatch.

## Current-study curriculum expansion

Added 30 self-contained lessons based on the current skills, reinforcement, CCNA and guided-lab records. Coverage: 11 Security+ mechanism/risk distinctions, five CCNA decisions, seven web/tool/lab decisions and seven Python/Go/crypto concepts. Existing 38 concept IDs and progress are retained. The expanded denominator can lower completion percentages without removing completed work.

Four focused practice routes make this content reachable without requiring completed introductory prerequisites. Route selection is a navigation choice and never imports inferred attainment. Default general recommendations retain their preparation-aware behaviour. Focused route completion is labelled separately from whole-library completion.

New questions have three options, a changed practice/reinforcement/check scenario, correct-answer explanation, common confusion and glossary. Optional confidence/assistance/reflection is saved per lesson attempt in the learner’s own SQLite database. Confidence defaults to unsure and assistance to unrecorded; a correct guess is not silently upgraded. Reflections are escaped text and not automatically graded. Quickfire supports the choices but retains its existing separate session record and does not write lesson attempts.

The visible pathway/nav label is now Utilising AI, preserving the existing ai URL/key and saved progress. Added lessons are generic learning scenarios; private grades and personal medical context have not been copied into the app.

Validation: 36 tests, including every concept through all five stages, acyclic prerequisites, unique answer choices, focused recommendations, wrong-answer non-progression, attempt/account isolation, Quickfire choice handling and rename checks. A checkpoint remains same-session changed practice unless independently repeated later; no automated 48–72-hour recall scheduling is claimed.

## Requested pathway totals

Expanded to 175 owned lessons / 875 activities: AI 10; foundations, security and network 25 each; practitioner and junior 30 each; registered and offensive 10 each; red team and exploit development 5 each. Added 107 complete records; retained all earlier 68 records unchanged. All new lessons have three distinct changed-scenario questions, feedback, an example, glossary and misconception. The professional-sounding path titles remain educational labels, not qualifications.

Progress bars now use owned activities as their denominator. Shared references include explicit cross-path mappings and transitive preparation links, displayed separately. This changes the reporting basis; it is not evidence of knowledge gained or lost. Current-study routes retain their original focused lists.

Catalogue JSON is cached by modification signature to avoid repeated parsing as content grows. Tests check exact counts, owned versus mapped evidence, preparation graph and all activity flows. The four focus routes and account-separated progress remain intact.
