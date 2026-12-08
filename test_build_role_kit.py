#!/usr/bin/env python3
"""Tests for build_role_kit.py.

    python3 -B ~/.claude/roles/handoff/test_build_role_kit.py

Each test builds from a small source tree in a temp directory, except the last
class, which builds each real kit's sources into a temp directory.
Nothing is written to ~/Downloads.
"""
import contextlib
import io
import pathlib
import re
import sys
import tempfile
import unittest
import zipfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build_role_kit as kit  # noqa: E402  (needs HERE on sys.path)

SKILL = """---
name: partner-sample
description: Use when the user asks for a sample partner step.
---

# Sample

Do the sample step, then list what waits on the user.
"""
GUIDE = """# Guide

%%SKILL_TABLE%%

## Project instructions

%%PROJECT_INSTRUCTIONS%%

## Memory page

%%MEMORY_TEMPLATE%%

## Skills

%%SKILLS%%
"""
PROJECT = "Route each request to the skill that owns it.\n"
MEMORY = "# Partnerships desk\n\n## Waiting on you\n"
RECIPIENT = re.compile(r"Jordan|Avery")


def upload_zips(bundle):
    with zipfile.ZipFile(bundle) as outer:
        return sorted(name for name in outer.namelist() if name.endswith(".zip"))


class KitCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = pathlib.Path(self.tmp.name)
        self.source = root / "src"
        self.guide = root / "out" / "kit.md"
        self.bundle = root / "out" / "kit-skills.zip"
        self.write("guide.md", GUIDE)
        self.write("project-instructions.md", PROJECT)
        self.write("notion-memory-template.md", MEMORY)
        self.write("skills/partner-sample/SKILL.md", SKILL)

    def write(self, rel, text):
        path = self.source / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def build(self, recipient=None):
        return kit.build_kit(self.source, self.guide, self.bundle, log=io.StringIO(), recipient=recipient)

    def assert_build_fails(self, expected, recipient=None):
        log = io.StringIO()
        code = kit.build_kit(self.source, self.guide, self.bundle, log=log, recipient=recipient)
        self.assertEqual(code, 1)
        self.assertIn(expected, log.getvalue())
        self.assertFalse(self.guide.exists(), "a failed build must not write the guide")
        self.assertFalse(self.bundle.exists(), "a failed build must not write the bundle")


class BuildOutputTest(KitCase):
    def test_guide_embeds_project_instructions_memory_template_and_skill(self):
        self.assertEqual(self.build(), 0)
        guide = self.guide.read_text(encoding="utf-8")
        self.assertIn(PROJECT, guide)
        self.assertIn(MEMORY, guide)
        self.assertIn(SKILL, guide)
        self.assertNotIn("%%", guide)

    def test_guide_lists_each_skill_with_its_description(self):
        self.build()
        guide = self.guide.read_text(encoding="utf-8")
        self.assertIn("| `partner-sample` | Use when the user asks for a sample partner step. |", guide)

    def test_guide_ends_with_exactly_one_newline(self):
        self.build()
        guide = self.guide.read_text(encoding="utf-8")
        self.assertTrue(guide.endswith("\n") and not guide.endswith("\n\n"))

    def test_bundle_holds_one_upload_zip_per_skill(self):
        self.write("skills/partner-other/SKILL.md", SKILL.replace("partner-sample", "partner-other"))
        self.build()
        self.assertEqual(upload_zips(self.bundle), ["partner-other.zip", "partner-sample.zip"])

    def test_upload_zip_holds_the_skill_folder_with_the_exact_file(self):
        self.build()
        with zipfile.ZipFile(self.bundle) as outer:
            inner = zipfile.ZipFile(io.BytesIO(outer.read("partner-sample.zip")))
        self.assertEqual(inner.namelist(), ["partner-sample/SKILL.md"])
        self.assertEqual(inner.read("partner-sample/SKILL.md").decode("utf-8"), SKILL)

    def test_bundle_carries_paste_ready_copies_of_the_two_texts(self):
        self.build()
        with zipfile.ZipFile(self.bundle) as outer:
            self.assertEqual(outer.read("project-instructions.md").decode("utf-8"), PROJECT)
            self.assertEqual(outer.read("notion-memory-template.md").decode("utf-8"), MEMORY)

    def test_rebuild_gives_identical_bytes(self):
        self.build()
        first = (self.guide.read_bytes(), self.bundle.read_bytes())
        self.build()
        self.assertEqual(first, (self.guide.read_bytes(), self.bundle.read_bytes()))


class SkillRulesTest(KitCase):
    def test_name_must_equal_folder_name(self):
        self.write("skills/partner-sample/SKILL.md", SKILL.replace("name: partner-sample", "name: partner-else"))
        self.assert_build_fails("must equal its folder name")

    def test_name_rejects_capitals_and_spaces(self):
        self.write("skills/Partner Sample/SKILL.md", SKILL.replace("name: partner-sample", "name: Partner Sample"))
        (self.source / "skills/partner-sample/SKILL.md").unlink()
        (self.source / "skills/partner-sample").rmdir()
        self.assert_build_fails("lowercase letters, digits and hyphens")

    def test_name_rejects_reserved_word(self):
        self.write("skills/claude-partner/SKILL.md", SKILL.replace("name: partner-sample", "name: claude-partner"))
        self.assert_build_fails("reserved word")

    def test_description_over_the_upload_limit_fails(self):
        long_description = "Use when " + "x" * kit.DESCRIPTION_LIMIT
        self.write("skills/partner-sample/SKILL.md", SKILL.replace(
            "Use when the user asks for a sample partner step.", long_description))
        self.assert_build_fails("description is")

    def test_description_with_a_colon_and_space_fails(self):
        # An unquoted YAML value ends at ": ", so the upload would read a broken description.
        self.write("skills/partner-sample/SKILL.md", SKILL.replace(
            "Use when the user asks for a sample partner step.", "Use for a brief: before and after."))
        self.assert_build_fails("plain YAML value")

    def test_description_with_a_space_and_hash_fails(self):
        self.write("skills/partner-sample/SKILL.md", SKILL.replace(
            "Use when the user asks for a sample partner step.", "Use for partner #1 threads."))
        self.assert_build_fails("plain YAML value")

    def test_description_starting_with_a_quote_fails(self):
        self.write("skills/partner-sample/SKILL.md", SKILL.replace(
            "Use when the user asks for a sample partner step.", '"Prep me" requests.'))
        self.assert_build_fails("plain YAML value")

    def test_missing_description_fails(self):
        self.write("skills/partner-sample/SKILL.md", SKILL.replace(
            "description: Use when the user asks for a sample partner step.\n", ""))
        self.assert_build_fails("description")

    def test_missing_frontmatter_fails(self):
        self.write("skills/partner-sample/SKILL.md", "# Sample\n")
        self.assert_build_fails("frontmatter")

    def test_body_over_the_line_guidance_fails(self):
        self.write("skills/partner-sample/SKILL.md", SKILL + "line\n" * kit.BODY_LINE_LIMIT)
        self.assert_build_fails("lines")

    def test_no_skills_fails(self):
        (self.source / "skills/partner-sample/SKILL.md").unlink()
        self.assert_build_fails("no skills")


class LeakTest(KitCase):
    def test_ticket_id_in_a_skill_fails(self):
        self.write("skills/partner-sample/SKILL.md", SKILL + "See SLS-916.\n")
        self.assert_build_fails("SLS-916")

    def test_owner_name_in_project_instructions_fails(self):
        self.write("project-instructions.md", PROJECT + "Dean said so.\n")
        self.assert_build_fails("Dean")

    def test_connector_tool_name_in_memory_template_fails(self):
        self.write("notion-memory-template.md", MEMORY + "Call mcp__notion__fetch.\n")
        self.assert_build_fails("mcp__")

    def test_em_dash_in_guide_fails(self):
        self.write("guide.md", GUIDE + "A line — with a dash.\n")
        self.assert_build_fails("—")

    def test_old_company_spelling_fails(self):
        self.write("skills/partner-sample/SKILL.md", SKILL + "RunPod Serverless.\n")
        self.assert_build_fails("RunPod")

    def test_recipient_name_is_allowed_in_the_guide(self):
        self.write("guide.md", GUIDE.replace("# Guide", "# Guide, prepared for Jordan Avery"))
        self.assertEqual(self.build(recipient=RECIPIENT), 0)

    def test_recipient_name_in_a_skill_fails(self):
        self.write("skills/partner-sample/SKILL.md", SKILL + "Ask Jordan.\n")
        self.assert_build_fails("recipient name outside the guide 'Jordan'", recipient=RECIPIENT)

    def test_kit_with_no_recipient_scans_for_no_name(self):
        self.write("skills/partner-sample/SKILL.md", SKILL + "Ask Jordan.\n")
        self.assertEqual(self.build(recipient=None), 0)


class TemplateTest(KitCase):
    def test_missing_directive_fails(self):
        self.write("guide.md", GUIDE.replace("%%SKILLS%%", "none"))
        self.assert_build_fails("%%SKILLS%% exactly once")

    def test_duplicated_directive_fails(self):
        self.write("guide.md", GUIDE + "%%MEMORY_TEMPLATE%%\n")
        self.assert_build_fails("%%MEMORY_TEMPLATE%% exactly once")

    def test_missing_source_file_fails(self):
        (self.source / "project-instructions.md").unlink()
        self.assert_build_fails("project-instructions.md")


class MainTest(KitCase):
    """The command line picks a kit by name; paths given on the line replace that kit's defaults."""

    def setUp(self):
        super().setUp()
        self.variants = {
            kit.DEFAULT_KIT: kit.Variant(self.source, self.guide, self.bundle, None),
            "other": kit.Variant(self.source, self.guide.with_name("other.md"), self.bundle.with_name("other.zip"), None),
        }

    def main(self, *argv):
        return kit.main(list(argv), variants=self.variants, log=io.StringIO())

    def test_no_kit_named_builds_the_default_kit(self):
        self.assertEqual(self.main(), 0)
        self.assertTrue(self.guide.exists() and self.bundle.exists())

    def test_named_kit_builds_to_its_own_outputs(self):
        self.assertEqual(self.main("--kit", "other"), 0)
        self.assertTrue(self.guide.with_name("other.md").exists())
        self.assertTrue(self.bundle.with_name("other.zip").exists())
        self.assertFalse(self.guide.exists(), "the default kit must not be built")

    def test_paths_on_the_command_line_replace_the_kit_defaults(self):
        guide = self.guide.with_name("elsewhere.md")
        bundle = self.bundle.with_name("elsewhere.zip")
        self.assertEqual(self.main("--kit", "other", str(guide), str(bundle)), 0)
        self.assertTrue(guide.exists() and bundle.exists())
        self.assertFalse(self.guide.with_name("other.md").exists())

    def test_unknown_kit_exits_without_writing(self):
        with contextlib.redirect_stderr(io.StringIO()) as usage, self.assertRaises(SystemExit) as stop:
            self.main("--kit", "nope")
        self.assertEqual(stop.exception.code, 2)
        self.assertIn("other", usage.getvalue(), "the usage text names the kits that exist")
        self.assertFalse(self.guide.exists())

    def test_kit_recipient_is_enforced(self):
        self.variants["other"] = self.variants["other"]._replace(recipient=RECIPIENT)
        self.write("skills/partner-sample/SKILL.md", SKILL + "Ask Jordan.\n")
        self.assertEqual(self.main("--kit", "other"), 1)


class RealKitTest(unittest.TestCase):
    """Each shipped kit builds from its real sources and carries its role skills."""

    def upload_zips_of(self, name):
        variant = kit.VARIANTS[name]
        with tempfile.TemporaryDirectory() as tmp:
            guide = pathlib.Path(tmp) / "kit.md"
            bundle = pathlib.Path(tmp) / "kit-skills.zip"
            log = io.StringIO()
            code = kit.build_kit(variant.source, guide, bundle, log=log, recipient=variant.recipient)
            self.assertEqual(code, 0, log.getvalue())
            return upload_zips(bundle)

    def test_partnerships_sources_build_with_the_three_role_skills(self):
        self.assertEqual(
            self.upload_zips_of("partnerships"),
            ["partner-comms.zip", "partner-pipeline.zip", "partner-prep.zip"],
        )

    def test_account_managers_sources_build_with_the_three_role_skills(self):
        self.assertEqual(
            self.upload_zips_of("account-managers"),
            ["account-book.zip", "account-comms.zip", "account-prep.zip"],
        )

    def test_account_managers_kit_names_no_recipient(self):
        self.assertIsNone(kit.VARIANTS["account-managers"].recipient)

    def test_each_kit_writes_to_its_own_files(self):
        outputs = [path for variant in kit.VARIANTS.values() for path in (variant.guide, variant.bundle)]
        self.assertEqual(len(outputs), len(set(outputs)), "two kits must never share an output file")

    def test_partnerships_is_the_default_kit(self):
        # The rebuild command recorded for the partnerships kit names no kit.
        self.assertEqual(kit.DEFAULT_KIT, "partnerships")


if __name__ == "__main__":
    unittest.main()
