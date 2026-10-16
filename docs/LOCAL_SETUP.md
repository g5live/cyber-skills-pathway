# Local setup

Use this guide for the current local prototype. For proposed hosted-product work, see [the roadmap](PRODUCT_ROADMAP.md) and [release readiness](RELEASE_READINESS.md).

## Run

Use Python 3.10+ from the project directory:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python cyber-skills-path.py
```

Open [the dashboard](http://127.0.0.1:5000). In PyCharm, select the project’s virtual environment and run `cyber-skills-path.py`. The separately started review server may use port 5057; that is not a different product installation.

## Progress and accounts

`progress.sqlite3` holds shared guest progress and the account directory. Passwords are hashed. Signed-in learners use individual databases in `progress-learners/`; new accounts start fresh and existing guest records remain intact.

Back up the base database **and** the learner directory. For a consistent file backup, stop the app before copying them. `PROGRESS_DB` selects another base path; its stem determines the corresponding `<stem>-learners/` directory. A copied database alone does not include all account progress.

The ignored `progress.session-secret` preserves signed-in sessions across restarts. Alternatively set `SECRET_KEY` in the server environment. Keep this secret private; replacing it invalidates existing signed cookies. `FLASK_DEBUG=1` enables development debugging.

Accounts are local to this installation. Cloud sync, email verification, password recovery and a hosted identity service are not implemented. Run locally while those product requirements are being developed.

## Optional AI tutor

The lessons and Utilising AI pathway work without live AI. To connect the tutor, configure these server/PyCharm environment variables:

| Variable | Purpose |
| --- | --- |
| `OPENAI_API_KEY` | The app owner’s API key, retained server-side |
| `OPENAI_TUTOR_MODEL` | A Responses API text model available to that API project |

The tutor uses the [Responses API](https://developers.openai.com/api/docs/guides/text) through the Python standard library. API usage is billed separately from a ChatGPT subscription. Keys are not entered into the learner interface or committed to source.

After explicit per-request confirmation, the app sends the learner’s question, lesson explanation and selected presentation level. Each question is independent; earlier tutor exchanges are not included. The app does not save tutor conversations and requests `store=false`; provider-side handling still follows the relevant API policies.

Replies are escaped text. The tutor has no execution tools and cannot award progress. It does not grade the optional written reflection. If the connection fails, the learner can continue with lesson notes. Tests mock the provider; live configuration, usefulness and product-scale usage controls remain to be verified before hosted release.

## Practice records

Lesson answers can include self-reported confidence, assistance and a reflection. Unknown assistance stays unrecorded. Recent attempts are available on the Practice routes page. Current Quickfire records its own session results without advancing saved lesson stages or writing lesson-attempt records.

Activity completion, recognition, independent application and delayed retention are different evidence. Adding content changes the coverage denominator. Pathway bars measure owned lessons; shared references are displayed separately. Automatic presentation uses completed cycles across the current catalogue, with thresholds of 25% and 65%; a manual experience choice overrides it.

## Checks and content

```bash
python -m unittest discover -s tests -v
```

The latest verified suite has 40 tests, including every lesson’s five-stage flow, account isolation, ownership counts, prerequisites, choices and tutor mocks. This does not establish instructional efficacy, full accessibility or production security.

- `data/learning.json`: lesson content and question variants.
- `data/pathway-targets.json`: requested pathway counts.
- `data/current-study.json`: the four focused practice routes.
- `data/guides/`: source for branded quick references.
- `docs/PATHWAY_CATALOGUE.md`: lesson index.

Catalogue data is cached by modification time and size. Keep existing concept IDs stable when extending content so saved progress stays associated with the right lesson. Use content/assessment versioning before changing what a completed historical lesson means.

## Guides and branding

Five field guides can be read online, downloaded as standalone branded HTML or printed to PDF. The original detailed PDFs remain unchanged legacy references. The original G5 emblem and locally bundled handwriting fonts follow [the brand guide](../assets/brand/BRAND.md); font licences are stored in `static/fonts/`.

The product roadmap includes a full provenance/licensing review before redistribution. Local availability alone is not the release rights review.
