"""Build, content, and guardrail checks for the drawing practice manual.

Run with:

    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import re
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import build_site  # noqa: E402


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def word_count(text: str) -> int:
    return len(re.findall(r"\b[\w'-]+\b", text))


def generated_files() -> list[Path]:
    return sorted(
        path
        for path in (ROOT / "site").rglob("*")
        if path.is_file()
    )


def digest(paths: list[Path]) -> str:
    hasher = hashlib.sha256()
    for path in paths:
        hasher.update(path.relative_to(ROOT).as_posix().encode("utf-8"))
        hasher.update(path.read_bytes())
    return hasher.hexdigest()


class LinkParser(HTMLParser):
    """Collect href, src, and id values from a page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.hrefs: list[str] = []
        self.srcs: list[str] = []
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = dict(attrs)
        if data.get("href"):
            self.hrefs.append(data["href"] or "")
        if data.get("src"):
            self.srcs.append(data["src"] or "")
        if data.get("id"):
            self.ids.add(data["id"] or "")


class SiteBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        with contextlib.redirect_stdout(io.StringIO()):
            cls.outputs = build_site.build()

    def test_build_creates_every_manual_page(self) -> None:
        expected = {
            ROOT / "site" / "docs" / f"{slug}.html"
            for slug, _, _ in build_site.MAIN_PAGES
        }
        expected |= {
            ROOT / "site" / "docs" / "templates" / f"{slug}.html"
            for slug, _ in build_site.TEMPLATE_PAGES
        }
        self.assertEqual(len(expected), 20)
        self.assertEqual(set(self.outputs), expected)
        for path in expected:
            self.assertTrue(path.is_file(), f"missing generated page: {path}")
            self.assertGreater(path.stat().st_size, 1500, f"thin page: {path}")

    def test_build_is_deterministic(self) -> None:
        before = digest(generated_files())
        with contextlib.redirect_stdout(io.StringIO()):
            build_site.build()
        after = digest(generated_files())
        self.assertEqual(before, after, "re-running the build changed generated files")

    def test_required_assets_and_licenses_exist(self) -> None:
        for relative in (
            "site/index.html",
            "site/tools.html",
            "site/assets/style.css",
            "site/assets/app.js",
            "site/assets/favicon.svg",
            "site/LICENSE",
            "site/LICENSE.txt",
        ):
            path = ROOT / relative
            self.assertTrue(path.is_file(), f"missing asset: {relative}")
            self.assertGreater(path.stat().st_size, 0, f"empty asset: {relative}")

    def test_every_internal_link_and_anchor_resolves(self) -> None:
        pages = sorted((ROOT / "site").rglob("*.html"))
        self.assertGreaterEqual(len(pages), 20)
        ids: dict[Path, set[str]] = {}
        parsed: dict[Path, LinkParser] = {}
        for page in pages:
            parser = LinkParser()
            parser.feed(read(page))
            parsed[page] = parser
            ids[page.resolve()] = parser.ids

        problems: list[str] = []
        for page, parser in parsed.items():
            for href in parser.hrefs:
                if href.startswith(("http://", "https://", "mailto:", "javascript:", "data:")):
                    continue
                if href.startswith("#"):
                    if href[1:] and href[1:] not in ids[page.resolve()]:
                        problems.append(f"{page.relative_to(ROOT)} -> {href} (missing anchor)")
                    continue
                target_text, _, fragment = href.partition("#")
                target = (page.parent / target_text).resolve()
                if not target.exists():
                    problems.append(f"{page.relative_to(ROOT)} -> {href} (missing file)")
                elif fragment and target.suffix == ".html" and fragment not in ids.get(target, set()):
                    problems.append(f"{page.relative_to(ROOT)} -> {href} (missing fragment)")
        self.assertEqual(problems, [], "\n".join(problems))

    def test_source_markdown_links_point_at_existing_files(self) -> None:
        problems: list[str] = []
        for source in sorted((ROOT / "docs").rglob("*.md")):
            text = read(source)
            for target_text in re.findall(r"\]\(([^)\s]+)\)", text):
                if target_text.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                target_path = target_text.partition("#")[0]
                if not target_path:
                    continue
                target = (source.parent / target_path).resolve()
                if not target.exists():
                    problems.append(f"{source.relative_to(ROOT)} -> {target_text}")
        self.assertEqual(problems, [], "\n".join(problems))

    def test_pages_are_well_formed_and_self_contained(self) -> None:
        external = re.compile(r'(?:href|src)="(?:https?:)?//')
        for page in sorted((ROOT / "site").rglob("*.html")):
            text = read(page)
            self.assertIn("<!doctype html>", text.lower(), str(page))
            self.assertIn('<html lang="en">', text, str(page))
            self.assertIn('name="viewport"', text, str(page))
            self.assertIn("<title>", text, str(page))
            self.assertNotRegex(text, external, f"external asset in {page}")
            self.assertNotIn("__PLACEHOLDER__", text)
            self.assertNotIn("TODO", text)

    def test_no_analytics_or_tracking_scripts(self) -> None:
        haystack = "\n".join(
            read(path)
            for path in (ROOT / "site").rglob("*")
            if path.suffix in {".html", ".js"}
        ).lower()
        for marker in ("google-analytics", "googletagmanager", "gtag(", "plausible.io", "segment.io", "hotjar"):
            self.assertNotIn(marker, haystack)

    def test_session_log_is_local_only(self) -> None:
        app = read(ROOT / "site" / "assets" / "app.js")
        self.assertIn("localStorage", app)
        self.assertIn("drawingPracticeSessions.v1", app)
        self.assertIn("Export JSON", read(ROOT / "site" / "tools.html"))
        self.assertNotRegex(app, r"\bfetch\s*\(")
        self.assertNotIn("XMLHttpRequest", app)
        self.assertNotIn("navigator.sendBeacon", app)

    def test_timer_controls_are_present(self) -> None:
        tools = read(ROOT / "site" / "tools.html")
        for element_id in (
            "gesture-timer",
            "timer-display",
            "timer-start",
            "timer-pause",
            "timer-reset",
            "timer-sound",
            "timer-rounds",
            "session-form",
            "log-entries",
            "log-export-json",
            "log-export-md",
            "log-clear",
        ):
            self.assertIn(f'id="{element_id}"', tools, f"missing control: {element_id}")


class ContentTests(unittest.TestCase):
    def test_license_has_exact_copyright_line(self) -> None:
        license_text = read(ROOT / "LICENSE")
        self.assertTrue(license_text.startswith("MIT License"))
        self.assertIn("Copyright (c) 2026 Asdale Dynamics, LLC", license_text)
        self.assertIn("Permission is hereby granted, free of charge", license_text)
        self.assertEqual(read(ROOT / "site" / "LICENSE"), license_text)
        self.assertEqual(read(ROOT / "site" / "LICENSE.txt"), license_text)

    def test_readme_credits_the_company_and_describes_the_project(self) -> None:
        readme = read(ROOT / "README.md")
        self.assertIn("Asdale Dynamics, LLC", readme)
        self.assertIn("MIT License", readme)
        self.assertIn("No image generation", readme)
        self.assertIn("python3 scripts/build_site.py", readme)
        self.assertIn("python3 -m unittest discover -s tests -v", readme)
        self.assertNotIn("Co-authored-by", readme)
        self.assertNotIn("TODO", readme)
        self.assertNotIn("TBD", readme)

    def test_manual_chapters_are_substantive(self) -> None:
        for slug, _, _ in build_site.MAIN_PAGES:
            source = ROOT / "docs" / f"{slug}.md"
            self.assertTrue(source.is_file(), f"missing chapter: {source}")
            self.assertGreaterEqual(word_count(read(source)), 500, f"chapter too thin: {source}")

    def test_exercises_and_prompts_meet_the_promise(self) -> None:
        exercises = read(ROOT / "docs" / "09-exercises.md")
        self.assertEqual(len(re.findall(r"^## Exercise \d+:", exercises, re.MULTILINE)), 12)

        prompts = read(ROOT / "docs" / "08-prompt-library.md")
        numbered_prompts = re.findall(r"^### \d+\.", prompts, re.MULTILINE)
        self.assertGreaterEqual(len(numbered_prompts), 30)
        self.assertIn("Do not use these prompts to generate images.", prompts)

    def test_all_templates_exist_and_are_linked_from_the_manual_index(self) -> None:
        index = read(ROOT / "docs" / "index.md")
        for slug, _ in build_site.TEMPLATE_PAGES:
            self.assertTrue((ROOT / "docs" / "templates" / f"{slug}.md").is_file())
            self.assertIn(f"templates/{slug}.md", index, f"template not listed in docs/index.md: {slug}")

    def test_readme_documents_every_chapter(self) -> None:
        readme = read(ROOT / "README.md")
        for slug, title, _ in build_site.MAIN_PAGES:
            self.assertIn(slug, readme, f"README does not mention {slug}")
            self.assertIn(title, readme, f"README does not mention {title}")

    def test_no_secrets_or_personal_data_patterns(self) -> None:
        candidates = [
            ROOT / "README.md",
            ROOT / "LICENSE",
            ROOT / "requirements.txt",
            *sorted((ROOT / "docs").rglob("*.md")),
            *sorted((ROOT / "site").rglob("*.html")),
            *sorted((ROOT / "site" / "assets").glob("*")),
            *sorted((ROOT / "scripts").glob("*.py")),
        ]
        secret_patterns = {
            "AWS access key": r"AKIA[0-9A-Z]{16}",
            "GitHub token": r"gh[pousr]_[A-Za-z0-9]{20,}",
            "OpenAI-style key": r"sk-[A-Za-z0-9]{20,}",
            "private key block": r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
            "assigned secret": r"(?i)(?:api[_-]?key|secret[_-]?key|password)\s*[:=]\s*['\"][^'\"]{8,}['\"]",
        }
        for path in candidates:
            text = read(path)
            for label, pattern in secret_patterns.items():
                self.assertIsNone(re.search(pattern, text), f"possible {label} in {path.relative_to(ROOT)}")

    def test_no_github_workflow_files(self) -> None:
        workflows = ROOT / ".github" / "workflows"
        self.assertFalse(workflows.exists() and any(workflows.iterdir()))

    def test_guardrails_are_stated_in_the_site(self) -> None:
        home = read(ROOT / "site" / "index.html")
        for phrase in (
            "No image-generation hype",
            "No analytics",
            "No accounts",
            "Copyright (c) 2026 Asdale Dynamics, LLC",
        ):
            self.assertIn(phrase, home)


if __name__ == "__main__":
    unittest.main()
