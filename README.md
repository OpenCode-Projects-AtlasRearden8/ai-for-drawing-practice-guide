# AI as a Drawing Practice Partner

A beginner-friendly manual for using AI as a coach, critic, and planning assistant while you build real drawing skills. No image-generation hype. No "type a prompt and become an artist" promises. Just a practical, local-first practice system you can use with pencil, paper, a timer, and a text or vision-capable AI chat.

Built by **Asdale Dynamics, LLC** for people who want plain-English AI education and tools they can actually use.

## Who this is for

- Adults who are new to drawing and want a structured place to start.
- Busy people, including healthcare workers and shift workers, who need short, low-energy practice options.
- Authors, teachers, and small-business owners who want to understand AI as a practice aid rather than a replacement for skill.
- Anyone who has tried random tutorials and wants a repeatable loop: look, draw, compare, adjust.

You do not need prior art experience. You do need a sketchbook, a pencil, and about 20 minutes.

## What you will learn

- How to use AI for planning, explanations, feedback, and record-keeping without outsourcing your eyes.
- How to find and verify references, including rights and privacy checks.
- How to run timed gesture drills from 30 seconds to 10 minutes.
- How to ask for composition feedback with a rubric that demands evidence.
- How to turn a vague goal into a four-week deliberate-practice cycle.
- How to notice over-reliance early and keep the skill in your hands.
- How to log progress honestly, review it weekly, and follow a realistic 30-day plan.

## What is inside

The manual is written in two formats:

- `docs/` — the source manual in Markdown, easy to read, print, edit, or publish.
- `site/` — a static HTML site generated from the manual, with a gesture timer and a local-only session log.

Every chapter, plus the copy-ready templates:

| Chapter | File | What it helps with |
| --- | --- | --- |
| Start Here | [`docs/index.md`](docs/index.md) | A 20-minute first session and the four ground rules |
| What AI Can and Cannot Do | [`docs/01-what-ai-can-and-cannot-do.md`](docs/01-what-ai-can-and-cannot-do.md) | Honest strengths, limits, and privacy basics |
| Set Up Your Practice Kit | [`docs/02-set-up-your-practice-kit.md`](docs/02-set-up-your-practice-kit.md) | A cheap, low-friction setup for real life |
| Working with References | [`docs/03-references.md`](docs/03-references.md) | Find, verify, and study references without copying |
| Gesture Timer Drills | [`docs/04-gesture-timer-drills.md`](docs/04-gesture-timer-drills.md) | Timed drills for action, weight, and structure |
| Composition Feedback | [`docs/05-composition-feedback.md`](docs/05-composition-feedback.md) | A rubric-based way to get useful critique |
| Deliberate Practice | [`docs/06-deliberate-practice.md`](docs/06-deliberate-practice.md) | Turn vague practice into measurable sessions |
| Avoiding Over-Reliance | [`docs/07-avoiding-over-reliance.md`](docs/07-avoiding-over-reliance.md) | Keep the skill in your hands and eyes |
| Prompt Library | [`docs/08-prompt-library.md`](docs/08-prompt-library.md) | Plain-English prompts you can copy and fill in |
| Exercises | [`docs/09-exercises.md`](docs/09-exercises.md) | Twelve complete exercises with reflection questions |
| Progress Logs | [`docs/10-progress-logs.md`](docs/10-progress-logs.md) | Simple logs, weekly reviews, and honest evidence |
| The 30-Day Plan | [`docs/11-30-day-plan.md`](docs/11-30-day-plan.md) | A realistic four-week practice schedule |
| Troubleshooting and FAQ | [`docs/12-troubleshooting.md`](docs/12-troubleshooting.md) | Common problems and honest fixes |
| Glossary | [`docs/13-glossary.md`](docs/13-glossary.md) | Plain-English definitions of practice terms |

### Copy-ready templates

- [Practice Session Log](docs/templates/practice-session-log.md)
- [Weekly Review](docs/templates/weekly-review.md)
- [Monthly Review](docs/templates/monthly-review.md)
- [Reference Log](docs/templates/reference-log.md)
- [Composition Critique](docs/templates/composition-critique.md)
- [Deliberate Practice Plan](docs/templates/deliberate-practice-plan.md)

## Quick start

1. Read `docs/index.md` or open the site.
2. Do the 20-minute first session.
3. Pick one focus for the week.
4. Log three sessions.
5. Review the log before adding more tools.

## Build and run the site

Requirements: Python 3.10+ and the `Markdown` package.

```bash
python3 -m pip install -r requirements.txt
python3 scripts/build_site.py
python3 -m http.server 8000 -d site
```

Then open `http://localhost:8000` in a browser.

The build is deterministic and uses only local files. The site has no analytics, no external fonts, no CDNs, no accounts, and no server-side code. The session log stores data in your browser's `localStorage`; it never leaves your device unless you export it.

If `pip` refuses to install into your system Python, use a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

## Test

```bash
python3 -m unittest discover -s tests -v
```

The tests rebuild the site, check every internal link and anchor, verify required pages and assets, confirm the build is deterministic, and enforce the project guardrails: MIT license, Asdale Dynamics attribution, no analytics, no external assets, no secret patterns, and no GitHub workflow files.

## Using and adapting the manual

- Read the Markdown in `docs/` directly, or serve the generated `site/` folder.
- Print the templates or copy them into a notebook or text file.
- If you adapt the manual, keep the MIT license notice and credit Asdale Dynamics, LLC.
- If you publish a derived version, replace the example references and review the privacy guidance for your own audience.

## Accessibility and local-first design

- Plain HTML, CSS, and vanilla JavaScript. No build step is required to view the generated site.
- System fonts, high-contrast colors, a light/dark theme, a skip link, and keyboard-friendly controls.
- Short sessions and low-energy options are built into the chapters, not added as an afterthought.
- The timer and session log work offline after the page loads. No account, no server, no analytics.

## Project layout

```text
.
├── docs/                 # Markdown manual and templates
│   └── templates/        # Practice logs and planning templates
├── scripts/
│   └── build_site.py     # Local static-site builder
├── site/                 # Generated static HTML site (committed)
│   └── assets/           # CSS and vanilla JavaScript
├── tests/
│   └── test_site.py      # Build, link, and content checks
├── LICENSE
├── README.md
└── STATUS.md
```

## Principles

- **Practice first, prompts second.** The drawing is the point. AI is a helper around the drawing.
- **Keep one hand on the wheel.** Make your own first pass before asking for feedback.
- **Verify references.** AI can invent titles, artists, and links. Check every source.
- **Protect privacy.** Do not upload private photos, faces, medical images, client work, or anything you do not have permission to share.
- **Use local tools when possible.** A local model or an offline checklist is often enough.
- **No fake expertise.** This manual is educational. It is not medical, legal, or financial advice.
- **No image generation.** This guide does not teach prompt-to-image workflows. It teaches observation, mark-making, and reflection.

## License

MIT License. See [LICENSE](LICENSE).

Copyright (c) 2026 Asdale Dynamics, LLC.

Asdale Dynamics, LLC is an Indiana limited liability company focused on beginner-friendly AI education, books and guides, and practical tools.
