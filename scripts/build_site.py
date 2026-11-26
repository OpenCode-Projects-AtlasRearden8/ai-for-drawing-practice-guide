#!/usr/bin/env python3
"""Build the static companion site from the Markdown manual.

No network access. No external templates. Re-running the build is safe.
"""

from __future__ import annotations

import html
import re
import shutil
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
SITE = ROOT / "site"
ASSETS = SITE / "assets"

MAIN_PAGES = [
    ("index", "Start Here", "A 20-minute first session and the four ground rules."),
    ("01-what-ai-can-and-cannot-do", "What AI Can and Cannot Do", "Honest strengths, limits, and privacy basics."),
    ("02-set-up-your-practice-kit", "Set Up Your Practice Kit", "A cheap, low-friction setup for real life."),
    ("03-references", "Working with References", "Find, verify, and study references without copying."),
    ("04-gesture-timer-drills", "Gesture Timer Drills", "Timed drills for action, weight, and structure."),
    ("05-composition-feedback", "Composition Feedback", "A rubric-based way to get useful critique."),
    ("06-deliberate-practice", "Deliberate Practice", "Turn vague practice into measurable sessions."),
    ("07-avoiding-over-reliance", "Avoiding Over-Reliance", "Keep the skill in your hands and eyes."),
    ("08-prompt-library", "Prompt Library", "Plain-English prompts you can copy and fill in."),
    ("09-exercises", "Exercises", "Twelve complete drawing exercises."),
    ("10-progress-logs", "Progress Logs", "Simple logs, weekly reviews, and honest evidence."),
    ("11-30-day-plan", "The 30-Day Plan", "A realistic four-week practice schedule."),
    ("12-troubleshooting", "Troubleshooting and FAQ", "Common problems and practical fixes."),
    ("13-glossary", "Glossary", "Plain-English definitions of practice terms."),
]

TEMPLATE_PAGES = [
    ("practice-session-log", "Practice Session Log"),
    ("weekly-review", "Weekly Review"),
    ("monthly-review", "Monthly Review"),
    ("reference-log", "Reference Log"),
    ("composition-critique", "Composition Critique"),
    ("deliberate-practice-plan", "Deliberate Practice Plan"),
]

NAV = [
    ("index", "Start"),
    ("04-gesture-timer-drills", "Drills"),
    ("08-prompt-library", "Prompts"),
    ("09-exercises", "Exercises"),
]

NAV_TOOLS = "Practice tools"


def md_to_html(text: str) -> tuple[str, str, "markdown.Markdown"]:
    md = markdown.Markdown(
        extensions=["extra", "sane_lists", "toc", "smarty"],
        extension_configs={"toc": {"toc_depth": "2-3", "permalink": False}},
    )
    body = md.convert(text)
    body = rewrite_internal_links(body)
    toc = md.toc
    return body, toc, md


def rewrite_internal_links(fragment: str) -> str:
    """Point Markdown document links at the generated HTML pages."""
    pattern = re.compile(r'href="(?![a-z]+:)([^"]+?)\.md(#[^"]*)?"', re.IGNORECASE)
    return pattern.sub(lambda m: f'href="{m.group(1)}.html{m.group(2) or ""}"', fragment)


def extract_title(body: str, fallback: str) -> str:
    match = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.DOTALL | re.IGNORECASE)
    if not match:
        return fallback
    return html.unescape(re.sub(r"<[^>]+>", "", match.group(1))).strip()


def word_count(body: str) -> int:
    text = re.sub(r"<[^>]+>", " ", body)
    return len(re.findall(r"\b[\w'-]+\b", html.unescape(text)))


def relative_prefix(output: Path) -> str:
    depth = len(output.relative_to(SITE).parent.parts)
    return "../" * depth


def nav_html(prefix: str, active_slug: str) -> str:
    items = []
    for slug, label in NAV:
        current = ' aria-current="page"' if slug == active_slug else ""
        items.append(f'<a href="{prefix}docs/{slug}.html"{current}>{label}</a>')
    items.append(f'<a href="{prefix}tools.html">{NAV_TOOLS}</a>')
    return "\n        ".join(items)


def page_template(
    *,
    title: str,
    description: str,
    body: str,
    toc: str,
    prefix: str,
    active_slug: str,
    words: int,
) -> str:
    safe_title = html.escape(title)
    safe_description = html.escape(description)
    toc_block = ""
    if toc and "<li>" in toc:
        toc_block = f"""
      <aside class="page-toc" aria-label="On this page">
        <details open>
          <summary>On this page</summary>
          {toc}
        </details>
      </aside>"""
    read_minutes = max(1, round(words / 220))
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{safe_description}">
  <meta name="color-scheme" content="light dark">
  <title>{safe_title} · AI as a Drawing Practice Partner</title>
  <link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{prefix}assets/style.css">
  <script defer src="{prefix}assets/app.js"></script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="wrap header-inner">
      <a class="brand" href="{prefix}index.html">
        <span class="brand-mark" aria-hidden="true">✎</span>
        <span class="brand-text">Drawing Practice <small>with AI</small></span>
      </a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
      <nav class="site-nav" id="site-nav" aria-label="Primary">
        {nav_html(prefix, active_slug)}
        <button class="theme-toggle" type="button" data-theme-toggle aria-label="Switch color theme">
          <span data-theme-label>Dark</span>
        </button>
      </nav>
    </div>
  </header>
  <main id="main">
    <div class="wrap page-shell">{toc_block}
      <article class="prose">
        <p class="page-meta">Beginner manual · {read_minutes} min read</p>
        {body}
        <div class="page-next">
          <a href="{prefix}docs/index.html">Back to the manual start</a>
          <a href="{prefix}tools.html">Open the practice timer</a>
        </div>
      </article>
    </div>
  </main>
  <footer class="site-footer">
    <div class="wrap footer-grid">
      <div>
        <p class="footer-brand">AI as a Drawing Practice Partner</p>
        <p class="footer-note">A local-first beginner manual. No analytics. No accounts. No image generation.</p>
      </div>
      <div>
        <p class="footer-heading">Manual</p>
        <a href="{prefix}docs/index.html">Start Here</a>
        <a href="{prefix}docs/04-gesture-timer-drills.html">Gesture Timer Drills</a>
        <a href="{prefix}docs/05-composition-feedback.html">Composition Feedback</a>
        <a href="{prefix}docs/08-prompt-library.html">Prompt Library</a>
      </div>
      <div>
        <p class="footer-heading">Practice</p>
        <a href="{prefix}docs/09-exercises.html">Exercises</a>
        <a href="{prefix}docs/10-progress-logs.html">Progress Logs</a>
        <a href="{prefix}docs/11-30-day-plan.html">30-Day Plan</a>
        <a href="{prefix}tools.html">Timer and session log</a>
      </div>
    </div>
    <div class="wrap footer-bottom">
      <p>Copyright (c) 2026 Asdale Dynamics, LLC. Released under the MIT License.</p>
      <p>Educational use only. Not medical, legal, or financial advice.</p>
    </div>
  </footer>
</body>
</html>
"""


def build() -> list[Path]:
    if not DOCS.is_dir():
        raise SystemExit(f"Missing docs directory: {DOCS}")

    generated_dir = SITE / "docs"
    if generated_dir.exists():
        shutil.rmtree(generated_dir)
    generated_dir.mkdir(parents=True, exist_ok=True)

    outputs: list[Path] = []

    for slug, fallback_title, description in MAIN_PAGES:
        source = DOCS / f"{slug}.md"
        if not source.is_file():
            raise SystemExit(f"Missing source page: {source}")
        text = source.read_text(encoding="utf-8")
        body, toc, _ = md_to_html(text)
        title = extract_title(body, fallback_title)
        output = generated_dir / f"{slug}.html"
        prefix = relative_prefix(output)
        output.write_text(
            page_template(
                title=title,
                description=description,
                body=body,
                toc=toc,
                prefix=prefix,
                active_slug=slug,
                words=word_count(body),
            ),
            encoding="utf-8",
        )
        outputs.append(output)

    templates_dir = generated_dir / "templates"
    templates_dir.mkdir(parents=True, exist_ok=True)
    for slug, fallback_title in TEMPLATE_PAGES:
        source = DOCS / "templates" / f"{slug}.md"
        if not source.is_file():
            raise SystemExit(f"Missing template page: {source}")
        text = source.read_text(encoding="utf-8")
        body, toc, _ = md_to_html(text)
        title = extract_title(body, fallback_title)
        output = templates_dir / f"{slug}.html"
        prefix = relative_prefix(output)
        output.write_text(
            page_template(
                title=title,
                description=f"Copy-ready template: {fallback_title}.",
                body=body,
                toc=toc,
                prefix=prefix,
                active_slug="",
                words=word_count(body),
            ),
            encoding="utf-8",
        )
        outputs.append(output)

    license_source = ROOT / "LICENSE"
    if license_source.is_file():
        shutil.copyfile(license_source, SITE / "LICENSE")
        shutil.copyfile(license_source, SITE / "LICENSE.txt")

    return outputs


def main() -> None:
    outputs = build()
    print(f"Built {len(outputs)} manual pages in {SITE.relative_to(ROOT)}")
    print("Open site/index.html or run: python3 -m http.server 8000 -d site")


if __name__ == "__main__":
    main()
