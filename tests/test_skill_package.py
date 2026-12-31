"""Offline validation for Bottery Studio standalone packaging, licensing, install scripts, and privacy."""
import os
import re
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

from PIL import Image, PngImagePlugin

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = REPO_ROOT / "skills" / "bottery-studio"
MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
HTML_ATTR_PATH_RE = re.compile(r'(?:href|src)="(gallery/[^"]+)"')
GALLERY_CODE_REF_RE = re.compile(r"`(gallery/[a-z0-9_-]+\.png)`")
GENERIC_ABSOLUTE_HOME_RE = re.compile(
    r"(?:^|[\s\"'(=:])(?:/(?:Users|home)/|[A-Za-z]:\\Users\\)[^\s\"')/\\]+"
)
GENERIC_FILE_URI_RE = re.compile(r"\bfile:" + r"///[^\s\"')]+")
PRIVATE_CREDENTIAL_RE = re.compile(
    r"(?:gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{35}|"
    r"-----BEGIN [A-Z ]+ PRIVATE KEY-----)"
)
PRIVATE_EMAIL_RE = re.compile(
    r"\b[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com\b|example\.com\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
PNG_TEXT_CHUNKS = {"tEXt", "zTXt", "iTXt"}
# Standard image rendering chunks + compliant C2PA/JUMBF box (caBX)
ALLOWED_PNG_CHUNKS = {
    "IHDR", "PLTE", "IDAT", "IEND",
    "tRNS", "cHRM", "gAMA", "iCCP", "sBIT", "sRGB", "cICP", "mDCV", "cLLI",
    "bKGD", "hIST", "pHYs", "sPLT", "caBX",
    *PNG_TEXT_CHUNKS,
}

# Compliant AI provenance / labeling keys allowed inside PNG text chunks (when values carry no privacy leak)
ALLOWED_PNG_TEXT_KEYS = {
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

# Privacy-sensitive or workflow-leaking PNG text keys
PRIVACY_PNG_TEXT_KEY_RE = re.compile(
    r"(?:comment|description|parameters|prompt|workflow|author|artist|owner|user|"
    r"filename|filepath|path|source_path|gps|serial|camera|device|make|model|exif)",
    re.IGNORECASE,
)

EXPECTED_RELEASE_FILES = {
    ".gitignore",
    "AGENTS.md",
    "CHANGELOG.md",
    "LICENSE",
    "PROJECT_PROGRESS.md",
    "README.md",
    "USAGE.md",
    "gallery/bear.png",
    "gallery/collie.png",
    "gallery/penguin.png",
    "gallery/raccoon.png",
    "gallery/red-panda.png",
    "gallery/squirrel-acorn.png",
    "gallery/squirrel-pear.png",
    "skills/bottery-studio/LICENSE",
    "skills/bottery-studio/SKILL.md",
    "skills/bottery-studio/agents/openai.yaml",
    "skills/bottery-studio/assets/references/pose-chest-hold.png",
    "skills/bottery-studio/assets/references/style-matte-clay.png",
    "skills/bottery-studio/references/license.md",
    "skills/bottery-studio/references/models.md",
    "skills/bottery-studio/references/prompts.md",
    "skills/bottery-studio/references/references.md",
    "skills/bottery-studio/scripts/preview.py",
    "tests/test_preview.py",
    "tests/test_skill_package.py",
}


def load_runtime_deny_patterns():
    """Load generic + optional externally injected regex patterns at runtime (never stored in git)."""
    patterns = [
        ("generic_home_path", GENERIC_ABSOLUTE_HOME_RE),
        ("generic_file_uri", GENERIC_FILE_URI_RE),
        ("private_credential", PRIVATE_CREDENTIAL_RE),
        ("private_email", PRIVATE_EMAIL_RE),
    ]
    raw_env = os.environ.get("BOTTERY_STUDIO_EXTRA_DENY_PATTERNS", "")
    for idx, line in enumerate(raw_env.splitlines(), start=1):
        expr = line.strip()
        if expr and not expr.startswith("#"):
            patterns.append((f"env_pattern_{idx}", re.compile(expr, re.IGNORECASE)))
    deny_file = os.environ.get("BOTTERY_STUDIO_DENY_PATTERNS_FILE", "").strip()
    if deny_file:
        for idx, line in enumerate(Path(deny_file).read_text(encoding="utf-8").splitlines(), start=1):
            expr = line.strip()
            if expr and not expr.startswith("#"):
                patterns.append((f"file_pattern_{idx}", re.compile(expr, re.IGNORECASE)))
    return patterns


def scan_text(content, patterns):
    """Return list of matched pattern category names without echoing matched text."""
    return [label for label, regex in patterns if regex.search(content)]


def parse_png_text_chunk(ctype, data):
    """Decode tEXt, zTXt, or iTXt chunk into (keyword, decoded_text) without dropping duplicates."""
    if ctype == "tEXt":
        sep = data.find(b"\x00")
        if sep < 0:
            return ("<malformed>", data.decode("latin-1", errors="replace"))
        return (data[:sep].decode("latin-1", errors="replace"), data[sep + 1 :].decode("latin-1", errors="replace"))
    if ctype == "zTXt":
        sep = data.find(b"\x00")
        if sep < 0 or sep + 2 > len(data):
            return ("<malformed>", "")
        key = data[:sep].decode("latin-1", errors="replace")
        comp_method = data[sep + 1]
        if comp_method != 0:
            return (key, "<unsupported_compression>")
        text = zlib.decompress(data[sep + 2 :]).decode("latin-1", errors="replace")
        return (key, text)
    if ctype == "iTXt":
        sep1 = data.find(b"\x00")
        if sep1 < 0 or sep1 + 3 > len(data):
            return ("<malformed>", "")
        key = data[:sep1].decode("latin-1", errors="replace")
        comp_flag = data[sep1 + 1]
        comp_method = data[sep1 + 2]
        rest = data[sep1 + 3 :]
        sep2 = rest.find(b"\x00")
        if sep2 < 0:
            return (key, "<malformed>")
        rest = rest[sep2 + 1 :]
        sep3 = rest.find(b"\x00")
        if sep3 < 0:
            return (key, "<malformed>")
        payload = rest[sep3 + 1 :]
        if comp_flag == 1:
            if comp_method != 0:
                return (key, "<unsupported_compression>")
            payload = zlib.decompress(payload)
        return (key, payload.decode("utf-8", errors="replace"))
    return ("<unknown>", "")


def inspect_png_chunks(path, patterns):
    """Low-level chunk-by-chunk PNG inspection: checks all chunks (pre/post-IDAT, duplicates,
    tEXt/iTXt/zTXt, eXIf, unknown/private chunks, and trailing bytes after IEND) while preserving
    compliant AI provenance labels and allowing clean 0-metadata PNGs."""
    raw = Path(path).read_bytes()
    findings = []
    if not raw.startswith(PNG_SIGNATURE):
        return ["invalid_png_signature"]

    pos = len(PNG_SIGNATURE)
    seen_iend = False
    while pos + 8 <= len(raw):
        length, raw_type = struct.unpack(">I4s", raw[pos : pos + 8])
        end = pos + 12 + length
        if end > len(raw):
            findings.append("truncated_png_chunk")
            break
        data = raw[pos + 8 : pos + 8 + length]
        expected_crc = struct.unpack(">I", raw[pos + 8 + length : end])[0]
        actual_crc = zlib.crc32(raw_type + data) & 0xFFFFFFFF
        if expected_crc != actual_crc:
            findings.append(f"bad_crc:{raw_type.decode('ascii', errors='replace')}")
        ctype = raw_type.decode("ascii", errors="replace")
        pos = end

        if ctype == "eXIf":
            findings.append("privacy_chunk:eXIf")
        elif ctype == "caBX":
            matched = scan_text(data.decode("latin-1", errors="ignore"), patterns)
            if matched:
                findings.extend(f"privacy_cabx_value:{m}" for m in matched)
        elif ctype in PNG_TEXT_CHUNKS:
            try:
                key, text_val = parse_png_text_chunk(ctype, data)
            except zlib.error:
                findings.append(f"corrupt_text_chunk:{ctype}")
                continue
            key_norm = key.strip().lower()
            if PRIVACY_PNG_TEXT_KEY_RE.search(key_norm):
                findings.append(f"privacy_text_key:{ctype}:{key_norm}")
                continue
            matched = scan_text(text_val, patterns)
            if matched:
                findings.extend(f"privacy_text_value:{ctype}:{m}" for m in matched)
                continue
            if key_norm not in ALLOWED_PNG_TEXT_KEYS:
                findings.append(f"unreviewed_text_key:{ctype}:{key_norm}")
        elif ctype not in ALLOWED_PNG_CHUNKS:
            findings.append(f"unknown_or_private_chunk:{ctype}")

        if ctype == "IEND":
            seen_iend = True
            if pos < len(raw):
                findings.append(f"trailing_bytes_after_IEND:{len(raw) - pos}")
            break

    if not seen_iend:
        findings.append("missing_IEND")
    return findings


def build_raw_chunk(ctype, data):
    raw_type = ctype.encode("ascii")
    crc = zlib.crc32(raw_type + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + raw_type + data + struct.pack(">I", crc)


def inject_chunk_before_iend(png_bytes, ctype, data):
    iend_marker = b"\x00\x00\x00\x00IEND\xaeB`\x82"
    idx = png_bytes.rfind(iend_marker)
    assert idx > 0
    return png_bytes[:idx] + build_raw_chunk(ctype, data) + png_bytes[idx:]


def list_release_tree_files(root):
    """Enumerate all actual files in the release tree (excluding VCS and local runtime caches)."""
    skip_dirs = {".git", ".venv", "__pycache__", ".pytest_cache"}
    result = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in skip_dirs)
        for fn in sorted(filenames):
            if fn in {".DS_Store"}:
                continue
            full = Path(dirpath) / fn
            result.append(str(full.relative_to(root)).replace("\\", "/"))
    return sorted(result)


class SkillPackageTests(unittest.TestCase):
    def test_frontmatter_and_agent_metadata(self):
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill_md.startswith("---\n"))
        parts = skill_md.split("---\n", 2)
        self.assertEqual(len(parts), 3)
        frontmatter = parts[1]
        self.assertIn("name: bottery-studio", frontmatter)
        self.assertIn("description:", frontmatter)
        self.assertIn("Bot", frontmatter)
        self.assertIn("15–30°", frontmatter)
        self.assertIn("非商用", frontmatter)

        agent_yaml = (SKILL_DIR / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("display_name:", agent_yaml)
        self.assertIn("short_description:", agent_yaml)
        self.assertIn("default_prompt:", agent_yaml)
        self.assertIn("$bottery-studio", agent_yaml)

    def test_license_files_finalized_whitelisted_and_matching(self):
        root_license = REPO_ROOT / "LICENSE"
        skill_license = SKILL_DIR / "LICENSE"
        skill_notice = SKILL_DIR / "references" / "license.md"
        self.assertTrue(root_license.is_file(), "Root LICENSE missing")
        self.assertTrue(skill_license.is_file(), "Standalone skill LICENSE missing")
        self.assertTrue(skill_notice.is_file(), "Standalone skill references/license.md missing")

        root_text = root_license.read_text(encoding="utf-8")
        skill_text = skill_license.read_text(encoding="utf-8")
        self.assertEqual(root_text, skill_text, "Skill LICENSE must match root LICENSE verbatim")
        self.assertIn("Bottery Studio 非商业用途许可 v1.0", root_text)
        self.assertIn("Bottery Studio Noncommercial License v1.0", root_text)
        self.assertIn("Reedphoto3", root_text)
        self.assertIn("https://github.com/Reedphoto3/bottery-studio/issues", root_text)
        self.assertIn("不属于 OSI 认可的开源许可证", root_text)
        self.assertIn("仅按实际用途判断", root_text)
        self.assertIn("仅在权利人依法有权许可的范围内适用", root_text)
        self.assertIn("references/license.md", root_text)

        for doc in (root_license, skill_license, skill_notice, REPO_ROOT / "README.md", REPO_ROOT / "USAGE.md"):
            doc_text = doc.read_text(encoding="utf-8")
            self.assertNotIn("草案", doc_text, f"Draft wording still present in {doc.name}")
            self.assertNotIn("Draft", doc_text, f"Draft wording still present in {doc.name}")
            self.assertNotIn("PolyForm", doc_text, f"Stale PolyForm reference in {doc.name}")

        if (REPO_ROOT / ".git").exists():
            for rel in ("LICENSE", "skills/bottery-studio/LICENSE", "skills/bottery-studio/references/license.md"):
                res = subprocess.run(
                    ["git", "-C", str(REPO_ROOT), "check-ignore", "--no-index", rel],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(res.returncode, 1, f"{rel} should not be ignored by .gitignore (rc={res.returncode})")

    def test_standalone_readonly_copy_without_gallery_resolves_links_assets_and_preview(self):
        patterns = load_runtime_deny_patterns()
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as work_tmp:
            tmp_root = Path(tmp)
            copied = tmp_root / "bottery-studio"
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
                    self.assertTrue(resolved.exists(), f"Broken relative link in {md_path.name}: {target}")
                    self.assertTrue(
                        resolved.is_relative_to(copied.resolve()),
                        f"Link escapes standalone skill dir in {md_path.name}: {target}",
                    )

            ref_dir = copied / "assets" / "references"
            expected_refs = {"style-matte-clay.png", "pose-chest-hold.png"}
            self.assertEqual({p.name for p in ref_dir.glob("*.png")}, expected_refs)
            pngs = sorted(ref_dir.glob("*.png"))
            for png in pngs:
                with Image.open(png) as im:
                    im.load()
                    self.assertEqual(im.width, im.height)
                    self.assertGreaterEqual(im.width, 512)
                self.assertEqual(inspect_png_chunks(png, patterns), [], f"{png.name} failed chunk screen")

            # Make standalone skill directory read-only and run preview.py from a different writable cwd
            for dirpath, _, filenames in os.walk(copied, topdown=False):
                for fn in filenames:
                    os.chmod(Path(dirpath) / fn, stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
                os.chmod(dirpath, stat.S_IRUSR | stat.S_IXUSR | stat.S_IRGRP | stat.S_IXGRP)
            try:
                work_dir = Path(work_tmp)
                out_sheet = work_dir / "standalone-preview.png"
                result = subprocess.run(
                    [sys.executable, "-B", str(copied / "scripts" / "preview.py"), "--out", str(out_sheet), *map(str, pngs)],
                    cwd=work_dir,
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                with Image.open(out_sheet) as sheet:
                    sheet.load()
                    self.assertEqual(sheet.size, (840, 48 + 88 * len(pngs)))
                self.assertEqual(inspect_png_chunks(out_sheet, patterns), [])
            finally:
                for dirpath, _, filenames in os.walk(copied):
                    os.chmod(dirpath, 0o755)
                    for fn in filenames:
                        os.chmod(Path(dirpath) / fn, 0o644)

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
        for rel_path in mentioned:
            target = (REPO_ROOT / rel_path).resolve()
            self.assertTrue(target.exists())
            self.assertTrue(target.is_relative_to(gallery_dir.resolve()))
            with Image.open(target) as im:
                im.load()
                self.assertEqual(im.width, im.height)
            self.assertEqual(inspect_png_chunks(target, patterns), [])

    def test_readme_local_links_and_gallery_tables_resolve(self):
        patterns = load_runtime_deny_patterns()
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("Bottery Studio · 给 Bot 捏个头像", readme)
        self.assertIn("Bot + Pottery", readme)
        self.assertIn("$bottery-studio", readme)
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
                im.load()
                self.assertEqual(im.width, im.height)
            self.assertEqual(inspect_png_chunks(REPO_ROOT / rel_path, patterns), [])

        tables = re.findall(r"<table>(.*?)</table>", readme, re.S)
        self.assertEqual(len(tables), 2)
        row1_cells = re.findall(r"<td\b[^>]*>(.*?)</td>", tables[0], re.S)
        row2_cells = re.findall(r"<td\b[^>]*>(.*?)</td>", tables[1], re.S)
        self.assertEqual(len(row1_cells), 4)
        self.assertEqual(len(row2_cells), 3)
        for cell in [*row1_cells, *row2_cells]:
            self.assertTrue(cell.strip(), "Empty placeholder <td> cell should not be used")

    def test_png_chunk_screening_regression_suite(self):
        patterns = load_runtime_deny_patterns()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base_png = root / "clean.png"
            Image.new("RGB", (32, 32), "white").save(base_png)
            base_bytes = base_png.read_bytes()

            # 1. Clean 0-metadata PNG passes (must NOT falsely assert violation for missing metadata)
            self.assertEqual(inspect_png_chunks(base_png, patterns), [])

            # 2. Compliant AI provenance labels pass
            ai_labeled = root / "ai-labeled.png"
            ai_meta = PngImagePlugin.PngInfo()
            ai_meta.add_text("AIGC", '{"Label":"1","ContentProducer":"example-tool"}')
            ai_meta.add_text("DigitalSourceType", "trainedAlgorithmicMedia")
            Image.new("RGB", (32, 32), "white").save(ai_labeled, pnginfo=ai_meta)
            self.assertEqual(inspect_png_chunks(ai_labeled, patterns), [])

            # 3. tEXt Comment placed AFTER IDAT (before IEND) must be caught
            post_idat = root / "post-idat-comment.png"
            post_idat.write_bytes(inject_chunk_before_iend(base_bytes, "tEXt", b"Comment\x00hidden after idat"))
            self.assertIn("privacy_text_key:tEXt:comment", inspect_png_chunks(post_idat, patterns))

            # 4. Duplicate same-name AIGC keys: first leaky, second clean -> MUST still be caught
            dup_key = root / "dup-aigc.png"
            fake_path = "/".join(["", "Users", "fictional-user", "secret.md"]).encode("utf-8")
            dup_bytes = inject_chunk_before_iend(base_bytes, "tEXt", b"AIGC\x00src=" + fake_path)
            dup_bytes = inject_chunk_before_iend(dup_bytes, "tEXt", b"AIGC\x00clean-label")
            dup_key.write_bytes(dup_bytes)
            self.assertIn("privacy_text_value:tEXt:generic_home_path", inspect_png_chunks(dup_key, patterns))

            # 5. zTXt compressed privacy chunk caught
            ztxt_png = root / "ztxt-leak.png"
            ztxt_payload = b"prompt\x00\x00" + zlib.compress(b"secret prompt")
            ztxt_png.write_bytes(inject_chunk_before_iend(base_bytes, "zTXt", ztxt_payload))
            self.assertIn("privacy_text_key:zTXt:prompt", inspect_png_chunks(ztxt_png, patterns))

            # 6. iTXt UTF-8 chunk (both uncompressed and compressed) caught
            itxt_uncomp = root / "itxt-uncomp.png"
            itxt_uncomp.write_bytes(
                inject_chunk_before_iend(base_bytes, "iTXt", b"AIGC\x00\x00\x00\x00\x00path=" + fake_path)
            )
            self.assertIn("privacy_text_value:iTXt:generic_home_path", inspect_png_chunks(itxt_uncomp, patterns))

            itxt_png = root / "itxt-leak.png"
            itxt_payload = b"AIGC\x00\x01\x00\x00\x00" + zlib.compress(b"path=" + fake_path)
            itxt_png.write_bytes(inject_chunk_before_iend(base_bytes, "iTXt", itxt_payload))
            self.assertIn("privacy_text_value:iTXt:generic_home_path", inspect_png_chunks(itxt_png, patterns))

            # 7. eXIf chunk caught
            exif_png = root / "exif-leak.png"
            exif_png.write_bytes(inject_chunk_before_iend(base_bytes, "eXIf", b"MM\x00*\x00\x00\x00\x08"))
            self.assertIn("privacy_chunk:eXIf", inspect_png_chunks(exif_png, patterns))

            # 8. Unknown private chunk flagged for manual review
            priv_chunk = root / "private-chunk.png"
            priv_chunk.write_bytes(inject_chunk_before_iend(base_bytes, "prIv", b"opaque"))
            self.assertIn("unknown_or_private_chunk:prIv", inspect_png_chunks(priv_chunk, patterns))

            # 9. Trailing bytes appended after IEND caught
            trailing = root / "trailing.png"
            trailing.write_bytes(base_bytes + b"EXTRA_TAIL")
            self.assertIn("trailing_bytes_after_IEND:10", inspect_png_chunks(trailing, patterns))

    def test_readme_install_scripts_idempotency_and_safety(self):
        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        sh_blocks = re.findall(r"```sh\n(.*?)```", readme, re.S)
        self.assertGreaterEqual(len(sh_blocks), 2, "Expected copy and symlink install blocks in README.md")
        copy_script, link_script = sh_blocks[0], sh_blocks[1]

        with tempfile.TemporaryDirectory() as home_tmp, tempfile.TemporaryDirectory() as wrong_tmp:
            env = {**os.environ, "HOME": home_tmp}

            # Wrong cwd must fail non-zero and NOT create a broken symlink
            bad = subprocess.run(["sh", "-c", link_script], cwd=wrong_tmp, env=env, capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0)
            target = Path(home_tmp) / ".agents" / "skills" / "bottery-studio"
            self.assertFalse(target.exists() or target.is_symlink())

            # First symlink install from repo root succeeds
            ok1 = subprocess.run(["sh", "-c", link_script], cwd=REPO_ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(ok1.returncode, 0, ok1.stderr)
            self.assertTrue(target.is_symlink() and (target / "SKILL.md").is_file())

            # Repeat symlink install on same target is idempotent (rc=0)
            ok2 = subprocess.run(["sh", "-c", link_script], cwd=REPO_ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(ok2.returncode, 0, ok2.stderr)

            # Dangling symlink must fail non-zero and print target path clearly
            target.unlink()
            target.symlink_to(Path(wrong_tmp) / "does-not-exist")
            dangling = subprocess.run(["sh", "-c", link_script], cwd=REPO_ROOT, env=env, capture_output=True, text=True)
            self.assertNotEqual(dangling.returncode, 0)
            self.assertIn(str(target), dangling.stderr)

            # Symlink pointing elsewhere must fail non-zero and remain untouched
            other_dir = Path(wrong_tmp) / "other-skill"
            other_dir.mkdir()
            target.unlink()
            target.symlink_to(other_dir)
            other_link = subprocess.run(["sh", "-c", link_script], cwd=REPO_ROOT, env=env, capture_output=True, text=True)
            self.assertNotEqual(other_link.returncode, 0)
            self.assertEqual(target.resolve(), other_dir.resolve())

            # Existing user directory must fail non-zero and NOT be overwritten
            target.unlink()
            target.mkdir(parents=True)
            marker = target / "user-keep.txt"
            marker.write_text("keep", encoding="utf-8")
            conflict_link = subprocess.run(["sh", "-c", link_script], cwd=REPO_ROOT, env=env, capture_output=True, text=True)
            self.assertNotEqual(conflict_link.returncode, 0)
            self.assertIn(str(target), conflict_link.stderr)
            self.assertEqual(marker.read_text(encoding="utf-8"), "keep")

            conflict_copy = subprocess.run(["sh", "-c", copy_script], cwd=REPO_ROOT, env=env, capture_output=True, text=True)
            self.assertNotEqual(conflict_copy.returncode, 0)
            self.assertIn(str(target), conflict_copy.stderr)
            self.assertEqual(marker.read_text(encoding="utf-8"), "keep")

            # Clean copy install succeeds and is standalone
            shutil.rmtree(target)
            ok_copy = subprocess.run(["sh", "-c", copy_script], cwd=REPO_ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(ok_copy.returncode, 0, ok_copy.stderr)
            self.assertTrue(target.is_dir() and not target.is_symlink())
            self.assertTrue((target / "SKILL.md").is_file() and (target / "LICENSE").is_file())

    def test_full_release_tree_manifest_and_privacy_scan(self):
        patterns = load_runtime_deny_patterns()
        actual_files = set(list_release_tree_files(REPO_ROOT))
        self.assertEqual(
            actual_files,
            EXPECTED_RELEASE_FILES,
            f"Unreviewed or missing release-tree files: extra={actual_files - EXPECTED_RELEASE_FILES}, missing={EXPECTED_RELEASE_FILES - actual_files}",
        )
        old_skill_name = "-".join(["clay", "avatar", "studio"])
        for rel in sorted(actual_files):
            path = REPO_ROOT / rel
            if path.suffix.lower() == ".png":
                self.assertEqual(inspect_png_chunks(path, patterns), [], f"PNG failed chunk screen: {rel}")
                continue
            content = path.read_text(encoding="utf-8")
            matched = scan_text(content, patterns)
            self.assertEqual(matched, [], f"Privacy pattern categories {matched} matched in {rel}")
            self.assertNotIn(old_skill_name, content, f"Stale old skill name in {rel}")

    def test_scanner_catches_fictional_sentinels(self):
        fake_mac_path = "/".join(["", "Users", "fictional-user", "sample.txt"])
        fake_win_path = "\\".join(["C:", "Users", "fictional-user", "sample.txt"])
        fake_uri = "file://" + "/tmp/fictional-sample.png"
        fake_email = "@".join(["someone", "personal-domain.org"])
        sentinel_patterns = [
            ("generic_home_path", GENERIC_ABSOLUTE_HOME_RE),
            ("generic_file_uri", GENERIC_FILE_URI_RE),
            ("private_email", PRIVATE_EMAIL_RE),
            ("fictional_sentinel", re.compile(r"FICTIONAL_SENTINEL_TOKEN")),
        ]
        self.assertIn("generic_home_path", scan_text(f"see {fake_mac_path}", sentinel_patterns))
        self.assertIn("generic_home_path", scan_text(f"see {fake_win_path}", sentinel_patterns))
        self.assertIn("generic_file_uri", scan_text(f"open {fake_uri}", sentinel_patterns))
        self.assertIn("private_email", scan_text(f"contact {fake_email}", sentinel_patterns))
        self.assertEqual(scan_text("noreply@users.noreply.github.com", sentinel_patterns), [])
        self.assertIn("fictional_sentinel", scan_text("FICTIONAL_SENTINEL_TOKEN", sentinel_patterns))
        self.assertEqual(scan_text("relative path assets/references/style-matte-clay.png", sentinel_patterns), [])
