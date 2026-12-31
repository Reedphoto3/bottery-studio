"""Offline validation for standalone clay-avatar-studio skill packaging, licensing, and privacy."""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, PngImagePlugin

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skills" / "clay-avatar-studio"
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
HTML_ATTR_PATH_RE = re.compile(r'(?:href|src)="(gallery/[^"]+)"')
GALLERY_CODE_REF_RE = re.compile(r"`(gallery/[a-z0-9_-]+\.png)`")
GENERIC_ABSOLUTE_HOME_RE = re.compile(
    r"(?:^|[\s\"'(=:])(?:/(?:Users|home)/|[A-Za-z]:\\Users\\)[^\s\"')/\\]+"
)
GENERIC_FILE_URI_RE = re.compile(r"\bfile:" + r"///[^\s\"')]+")

# Standard display/color chunks and compliant AI provenance/labeling fields are allowed.
ALLOWED_PNG_METADATA_KEYS = {
    "srgb",
    "gamma",
    "dpi",
    "icc_profile",
    "chromaticity",
    "aspect",
    "transparency",
    "aigc",
    "aigc_label",
    "ai_generated",
    "c2pa",
    "contentcredentials",
    "digitalsourcetype",
    "digital_source_type",
    "provenance",
    "source_type",
}

# Privacy-sensitive or workflow-leaking PNG metadata keys are blocked.
PRIVACY_PNG_METADATA_KEY_RE = re.compile(
    r"(?:comment|description|parameters|prompt|workflow|author|artist|owner|user|"
    r"filename|filepath|path|source_path|gps|serial|camera|device|make|model|exif)",
    re.IGNORECASE,
)


def load_runtime_deny_patterns():
    """Load optional externally injected regex patterns at runtime (never stored in git)."""
    patterns = [
        ("generic_home_path", GENERIC_ABSOLUTE_HOME_RE),
        ("generic_file_uri", GENERIC_FILE_URI_RE),
    ]
    raw_env = os.environ.get("CLAY_AVATAR_EXTRA_DENY_PATTERNS", "")
    for idx, line in enumerate(raw_env.splitlines(), start=1):
        expr = line.strip()
        if expr and not expr.startswith("#"):
            patterns.append((f"env_pattern_{idx}", re.compile(expr, re.IGNORECASE)))
    deny_file = os.environ.get("CLAY_AVATAR_DENY_PATTERNS_FILE", "").strip()
    if deny_file:
        for idx, line in enumerate(Path(deny_file).read_text(encoding="utf-8").splitlines(), start=1):
            expr = line.strip()
            if expr and not expr.startswith("#"):
                patterns.append((f"file_pattern_{idx}", re.compile(expr, re.IGNORECASE)))
    return patterns


def scan_text(content, patterns):
    """Return list of matched pattern category names without echoing matched text."""
    return [label for label, regex in patterns if regex.search(content)]


def inspect_png_metadata(path, patterns):
    """Screen PNG metadata for privacy leaks while preserving compliant AI provenance labels."""
    findings = []
    with Image.open(path) as im:
        for key, value in im.info.items():
            key_norm = str(key).strip().lower()
            if key_norm == "exif" or PRIVACY_PNG_METADATA_KEY_RE.search(key_norm):
                findings.append(f"privacy_key:{key_norm}")
                continue
            text_val = value.decode("utf-8", errors="ignore") if isinstance(value, (bytes, bytearray)) else str(value)
            matched = scan_text(text_val, patterns)
            if matched:
                findings.extend(f"privacy_value:{m}" for m in matched)
                continue
            if key_norm not in ALLOWED_PNG_METADATA_KEYS:
                findings.append(f"unreviewed_metadata_key:{key_norm}")
    return findings


class SkillPackageTests(unittest.TestCase):
    def test_frontmatter_and_agent_metadata(self):
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill_md.startswith("---\n"))
        parts = skill_md.split("---\n", 2)
        self.assertEqual(len(parts), 3)
        frontmatter = parts[1]
        self.assertIn("name: clay-avatar-studio", frontmatter)
        self.assertIn("description:", frontmatter)
        self.assertIn("SOUL.md", frontmatter)
        self.assertIn("Bot", frontmatter)
        self.assertIn("15–30°", frontmatter)
        self.assertIn("非商用", frontmatter)

        agent_yaml = (SKILL_DIR / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("display_name:", agent_yaml)
        self.assertIn("short_description:", agent_yaml)
        self.assertIn("default_prompt:", agent_yaml)

    def test_license_files_verbatim_whitelisted_and_present_in_standalone_copy(self):
        root_license = REPO_ROOT / "LICENSE"
        skill_license = SKILL_DIR / "LICENSE"
        skill_notice = SKILL_DIR / "references" / "license.md"
        self.assertTrue(root_license.is_file(), "Root LICENSE missing")
        self.assertTrue(skill_license.is_file(), "Standalone skill LICENSE missing")
        self.assertTrue(skill_notice.is_file(), "Standalone skill references/license.md missing")

        root_text = root_license.read_text(encoding="utf-8")
        skill_text = skill_license.read_text(encoding="utf-8")
        self.assertEqual(root_text, skill_text, "Skill LICENSE must match root LICENSE verbatim")
        self.assertIn("Bottery Studio 非商业用途许可（草案）", root_text)
        self.assertIn("Bottery Studio Noncommercial License (Draft)", root_text)
        self.assertIn("不属于 OSI 认可的开源许可证", root_text)
        self.assertIn("仅按实际用途判断", root_text)
        self.assertIn("另行书面授权", root_text)
        for doc in (
            root_license,
            skill_license,
            skill_notice,
            REPO_ROOT / "README.md",
            REPO_ROOT / "USAGE.md",
            REPO_ROOT / "CHANGELOG.md",
            REPO_ROOT / "PROJECT_PROGRESS.md",
        ):
            doc_text = doc.read_text(encoding="utf-8")
            self.assertNotIn("PolyForm", doc_text, f"Stale PolyForm reference in {doc.name}")
            self.assertNotIn("Clay Avatar Studio", doc_text, f"Stale old brand in {doc.name}")

        # Verify .gitignore allows LICENSE files when inside a git checkout
        if (REPO_ROOT / ".git").exists():
            for rel in ("LICENSE", "skills/clay-avatar-studio/LICENSE", "skills/clay-avatar-studio/references/license.md"):
                res = subprocess.run(
                    ["git", "-C", str(REPO_ROOT), "check-ignore", rel],
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(res.returncode, 0, f"{rel} is ignored by .gitignore")

    def test_standalone_copy_without_gallery_resolves_links_assets_license_and_preview(self):
        patterns = load_runtime_deny_patterns()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            copied = tmp_root / "clay-avatar-studio"
            shutil.copytree(SKILL_DIR, copied)
            self.assertFalse((tmp_root / "gallery").exists())
            self.assertTrue((copied / "LICENSE").is_file())

            md_files = [copied / "SKILL.md", *sorted((copied / "references").glob("*.md"))]
            self.assertGreaterEqual(len(md_files), 5)
            for md_path in md_files:
                text = md_path.read_text(encoding="utf-8")
                for target in MARKDOWN_LINK_RE.findall(text):
                    if target.startswith(("http://", "https://", "#")):
                        continue
                    rel_part = target.split("#", 1)[0]
                    resolved = (md_path.parent / rel_part).resolve()
                    self.assertTrue(
                        resolved.exists(),
                        f"Broken relative link in {md_path.name}: {target}",
                    )
                    self.assertTrue(
                        resolved.is_relative_to(copied.resolve()),
                        f"Link escapes standalone skill dir in {md_path.name}: {target}",
                    )

            ref_dir = copied / "assets" / "references"
            expected_refs = {
                "style-matte-clay.png",
                "pose-chest-hold.png",
            }
            actual_refs = {p.name for p in ref_dir.glob("*.png")}
            self.assertEqual(
                actual_refs,
                expected_refs,
                f"Bundled references should stay lean (expected {expected_refs}, got {actual_refs})",
            )
            pngs = sorted(ref_dir.glob("*.png"))
            for png in pngs:
                with Image.open(png) as im:
                    self.assertEqual(im.width, im.height, f"{png.name} must be square")
                    self.assertGreaterEqual(im.width, 512, f"{png.name} too small")
                self.assertEqual(inspect_png_metadata(png, patterns), [], f"{png.name} failed metadata screen")

            out_sheet = tmp_root / "standalone-preview.png"
            result = subprocess.run(
                [sys.executable, str(copied / "scripts" / "preview.py"), "--out", str(out_sheet), *map(str, pngs)],
                cwd=copied,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            with Image.open(out_sheet) as sheet:
                self.assertEqual(sheet.size, (840, 48 + 88 * len(pngs)))
            self.assertEqual(inspect_png_metadata(out_sheet, patterns), [])

    def test_optional_gallery_references_exist_in_full_repo(self):
        gallery_dir = REPO_ROOT / "gallery"
        if not gallery_dir.is_dir():
            self.skipTest("Standalone installation without parent gallery/")
        patterns = load_runtime_deny_patterns()
        ref_doc = (SKILL_DIR / "references" / "references.md").read_text(encoding="utf-8")
        mentioned = sorted(set(GALLERY_CODE_REF_RE.findall(ref_doc)))
        expected_gallery = sorted([
            "gallery/collie.png",
            "gallery/bear.png",
            "gallery/penguin.png",
            "gallery/squirrel-acorn.png",
            "gallery/raccoon.png",
            "gallery/red-panda.png",
            "gallery/squirrel-pear.png",
        ])
        self.assertEqual(mentioned, expected_gallery)
        for removed in ("tabby.png", "shiba.png", "fox.png", "rabbit.png", "owl.png", "otter.png"):
            self.assertNotIn(f"gallery/{removed}", ref_doc)
            self.assertFalse((gallery_dir / removed).exists(), f"Removed gallery image still present: {removed}")
        for rel_path in mentioned:
            target = (REPO_ROOT / rel_path).resolve()
            self.assertTrue(target.exists(), f"Optional gallery reference missing: {rel_path}")
            self.assertTrue(target.is_relative_to(gallery_dir.resolve()))
            with Image.open(target) as im:
                self.assertEqual(im.width, im.height)
            self.assertEqual(inspect_png_metadata(target, patterns), [])

    def test_readme_local_links_and_gallery_tables_resolve(self):
        patterns = load_runtime_deny_patterns()
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("Bottery Studio · 给 Bot 捏个头像", readme)
        self.assertIn("Bot + Pottery", readme)
        for target in MARKDOWN_LINK_RE.findall(readme):
            if target.startswith(("http://", "https://", "#")):
                continue
            rel_part = target.split("#", 1)[0]
            resolved = (REPO_ROOT / rel_part).resolve()
            self.assertTrue(resolved.exists(), f"Broken README link: {target}")
            self.assertTrue(resolved.is_relative_to(REPO_ROOT.resolve()))
        ordered_expected = [
            "gallery/collie.png",
            "gallery/bear.png",
            "gallery/penguin.png",
            "gallery/squirrel-acorn.png",
            "gallery/raccoon.png",
            "gallery/red-panda.png",
            "gallery/squirrel-pear.png",
        ]
        html_src_order = re.findall(r'src="(gallery/[^"]+)"', readme)
        html_gallery_refs = sorted(set(HTML_ATTR_PATH_RE.findall(readme)))
        disk_gallery_pngs = sorted(f"gallery/{p.name}" for p in (REPO_ROOT / "gallery").glob("*.png"))
        self.assertEqual(len(disk_gallery_pngs), 7)
        self.assertEqual(html_src_order, ordered_expected)
        self.assertEqual(html_gallery_refs, disk_gallery_pngs)
        self.assertNotIn("<details>", readme)
        for removed in ("tabby.png", "shiba.png", "fox.png", "rabbit.png", "owl.png", "otter.png"):
            self.assertNotIn(f"gallery/{removed}", readme)
        self.assertEqual(
            (SKILL_DIR / "assets" / "references" / "style-matte-clay.png").read_bytes(),
            (REPO_ROOT / "gallery" / "penguin.png").read_bytes(),
        )
        self.assertEqual(
            (SKILL_DIR / "assets" / "references" / "pose-chest-hold.png").read_bytes(),
            (REPO_ROOT / "gallery" / "squirrel-pear.png").read_bytes(),
        )
        for rel_path in html_gallery_refs:
            with Image.open(REPO_ROOT / rel_path) as im:
                self.assertEqual(im.width, im.height)
            self.assertEqual(inspect_png_metadata(REPO_ROOT / rel_path, patterns), [])

        # Ensure compact 4 + 3 centered tables with zero empty placeholder <td> cells
        tables = re.findall(r"<table>(.*?)</table>", readme, re.S)
        self.assertEqual(len(tables), 2)
        row1_cells = re.findall(r"<td\b[^>]*>(.*?)</td>", tables[0], re.S)
        row2_cells = re.findall(r"<td\b[^>]*>(.*?)</td>", tables[1], re.S)
        self.assertEqual(len(row1_cells), 4)
        self.assertEqual(len(row2_cells), 3)
        for cell in [*row1_cells, *row2_cells]:
            self.assertTrue(cell.strip(), "Empty placeholder <td> cell should not be used")

    def test_png_metadata_screening_allows_ai_labels_and_blocks_privacy_fields(self):
        patterns = load_runtime_deny_patterns()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            ai_labeled = root / "ai-labeled.png"
            ai_meta = PngImagePlugin.PngInfo()
            ai_meta.add_text("AIGC", '{"Label":"1","ContentProducer":"example-tool"}')
            ai_meta.add_text("DigitalSourceType", "trainedAlgorithmicMedia")
            Image.new("RGB", (64, 64), "white").save(ai_labeled, pnginfo=ai_meta)
            self.assertEqual(inspect_png_metadata(ai_labeled, patterns), [])

            leaky_prompt = root / "leaky-prompt.png"
            bad_meta = PngImagePlugin.PngInfo()
            bad_meta.add_text("parameters", "private prompt text")
            Image.new("RGB", (64, 64), "white").save(leaky_prompt, pnginfo=bad_meta)
            self.assertTrue(inspect_png_metadata(leaky_prompt, patterns))

            leaky_path_in_label = root / "leaky-path-in-label.png"
            fake_path = "/".join(["", "Users", "fictional-user", "secret.md"])
            path_meta = PngImagePlugin.PngInfo()
            path_meta.add_text("AIGC", f"source={fake_path}")
            Image.new("RGB", (64, 64), "white").save(leaky_path_in_label, pnginfo=path_meta)
            self.assertIn("privacy_value:generic_home_path", inspect_png_metadata(leaky_path_in_label, patterns))

    def test_scanner_catches_fictional_sentinels(self):
        fake_mac_path = "/".join(["", "Users", "fictional-user", "sample.txt"])
        fake_win_path = "\\".join(["C:", "Users", "fictional-user", "sample.txt"])
        fake_uri = "file://" + "/tmp/fictional-sample.png"
        sentinel_patterns = [
            ("generic_home_path", GENERIC_ABSOLUTE_HOME_RE),
            ("generic_file_uri", GENERIC_FILE_URI_RE),
            ("fictional_sentinel", re.compile(r"FICTIONAL_SENTINEL_TOKEN")),
        ]
        self.assertIn("generic_home_path", scan_text(f"see {fake_mac_path}", sentinel_patterns))
        self.assertIn("generic_home_path", scan_text(f"see {fake_win_path}", sentinel_patterns))
        self.assertIn("generic_file_uri", scan_text(f"open {fake_uri}", sentinel_patterns))
        self.assertIn("fictional_sentinel", scan_text("FICTIONAL_SENTINEL_TOKEN", sentinel_patterns))
        self.assertEqual(scan_text("relative path assets/references/style-matte-clay.png", sentinel_patterns), [])

    def test_repo_text_files_pass_generic_and_runtime_privacy_scan(self):
        patterns = load_runtime_deny_patterns()
        text_files = [
            REPO_ROOT / "LICENSE",
            REPO_ROOT / "README.md",
            REPO_ROOT / "USAGE.md",
            REPO_ROOT / "AGENTS.md",
            REPO_ROOT / "PROJECT_PROGRESS.md",
            REPO_ROOT / "CHANGELOG.md",
            REPO_ROOT / ".gitignore",
            SKILL_DIR / "LICENSE",
            SKILL_DIR / "SKILL.md",
            SKILL_DIR / "agents" / "openai.yaml",
            SKILL_DIR / "scripts" / "preview.py",
            *sorted((SKILL_DIR / "references").glob("*.md")),
            REPO_ROOT / "tests" / "test_preview.py",
            REPO_ROOT / "tests" / "test_skill_package.py",
        ]
        for path in text_files:
            content = path.read_text(encoding="utf-8")
            matched = scan_text(content, patterns)
            self.assertEqual(
                matched,
                [],
                f"Privacy pattern categories {matched} matched in {path.relative_to(REPO_ROOT)}",
            )
