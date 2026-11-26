# STATUS

**Project:** AI as a Drawing Practice Partner
**Owner:** Asdale Dynamics, LLC
**Status:** Complete for the current scope. Built, tested, and committed locally.
**Last verified:** 2026-11-25

## What was built

A substantive beginner manual on using AI as a drawing practice partner, without image-generation hype. The repository contains both the Markdown source and a generated static HTML companion site.

- **14 manual chapters** in `docs/`:
  - Start Here
  - What AI Can and Cannot Do
  - Set Up Your Practice Kit
  - Working with References
  - Gesture Timer Drills
  - Composition Feedback
  - Deliberate Practice
  - Avoiding Over-Reliance
  - Prompt Library (33 plain-English prompts)
  - Exercises (12 complete exercises)
  - Progress Logs
  - The 30-Day Plan
  - Troubleshooting and FAQ
  - Glossary
- **Six copy-ready templates** in `docs/templates/`: practice session log, weekly review, monthly review, reference log, composition critique, and deliberate-practice plan.
- **Static HTML site** generated into `site/` by `scripts/build_site.py`:
  - Landing page with a clear promise, practice loop, chapter cards, template links, and ground rules.
  - 20 generated manual pages (14 chapters plus 6 templates).
  - `site/tools.html` with a local-only gesture timer and a four-line session log.
  - Vanilla CSS and JavaScript assets. No frameworks, CDNs, external fonts, analytics, accounts, or server-side code.
  - Light/dark theme, skip link, keyboard-friendly navigation, and responsive layout.
- **Local-only session log** using `localStorage`, with JSON and Markdown export, individual deletion, delete-all, and a storage-unavailable warning.
- **Tests** in `tests/test_site.py` covering build output, deterministic rebuilds, internal links and anchors, required assets, page structure, local-only behavior, license, README, content depth, templates, secrets, and project guardrails.
- **Documentation and project files:** improved `README.md`, `LICENSE`, `requirements.txt`, `.gitignore`, and this `STATUS.md`.

## How to run it

Requirements: Python 3.10+ and the `Markdown` package.

```bash
python3 -m pip install -r requirements.txt
python3 scripts/build_site.py
python3 -m http.server 8000 -d site
```

Open `http://localhost:8000`.

To use a virtual environment if system Python blocks installs:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 scripts/build_site.py
python3 -m http.server 8000 -d site
```

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

The Markdown manual can also be read directly in `docs/` without building anything.

## Verification results

Verified on 2026-11-25:

- `python3 scripts/build_site.py` completed successfully and generated **20 manual pages**.
- `python3 -m unittest discover -s tests -v` passed **18 tests**.
- Re-running the build produced identical generated files (deterministic build check).
- Every internal HTML link and fragment resolved; every source Markdown link pointed at an existing file.
- Required pages and assets existed and were non-empty.
- Generated pages had `lang="en"`, a viewport meta tag, a title, no external asset references, and no placeholder/TODO text.
- Duplicate-ID scan across generated HTML found none.
- `node --check site/assets/app.js` passed.
- A local `http.server` returned HTTP 200 for `/`, `/tools.html`, `/docs/index.html`, `/docs/templates/practice-session-log.html`, `/assets/app.js`, and `/LICENSE`.
- The LICENSE begins with `MIT License` and contains the exact line `Copyright (c) 2026 Asdale Dynamics, LLC`.
- README credits Asdale Dynamics, LLC, documents every chapter, includes build and test commands, and states the no-image-generation position.
- Secret-pattern scan found no API keys, tokens, passwords, or private-key blocks in project content.
- No `.github/workflows` files were added.

## Known gaps

- **No headless browser test.** The timer and session log are verified by source-level contract checks, JavaScript syntax checking, and manual page serving, but not by an automated DOM/browser test. A future addition could use Playwright or a similar tool.
- **No cross-browser or visual-regression testing.** The CSS is responsive and tested for structure, but it has not been screenshot-tested across devices.
- **No curated external reference list.** The references chapter teaches a verification method rather than listing specific images, deliberately avoiding stale or unverified links.
- **No live AI integration.** Prompts are plain text for use in any chat tool. This keeps the project local-first and avoids API keys, vendor lock-in, and privacy surprises.
- **No CI workflow.** Per project constraints, `.github/workflows` files were not added. Tests are run locally.
- **Content is educational only.** It is not medical, legal, or financial advice, and it has not had a professional medical or legal review.
- **No image generation features or examples.** This is intentional and matches the original goal.

## Maintenance notes

- Edit the Markdown in `docs/`, then rebuild the site. Do not hand-edit generated files under `site/docs/`.
- The landing page (`site/index.html`) and tools page (`site/tools.html`) are hand-maintained; the chapter and template pages are generated.
- If chapter files are added, update `MAIN_PAGES` or `TEMPLATE_PAGES` in `scripts/build_site.py`, then rebuild and run the tests.
- Keep the MIT copyright line exactly as `Copyright (c) 2026 Asdale Dynamics, LLC`.

Copyright (c) 2026 Asdale Dynamics, LLC. Released under the MIT License.
