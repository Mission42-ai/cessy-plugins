"""Tests for scripts/check.py. Run: python3 -m unittest discover -s scripts -p 'test_*.py'"""

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check  # noqa: E402

PLUGIN = os.path.join("plugins", "cessy-builder")

KIT = {
    "kit_version": 1,
    "min_supported_kit_version": 1,
    "rules": [
        {"id": "BD-DATA", "loosenable": "with-decision"},
        {"id": "BD-GOVERNANCE", "loosenable": "never"},
        {"id": "SR-REVIEW", "loosenable": "with-decision"},
    ],
    "routine_topic_skills": ["plan", "deliver", "steward"],
    "loosening_phrases": ["without asking"],
}

RISK = (
    "# Risk\n\n| ID | The change touches | Loosenable |\n|---|---|---|\n"
    "| BD-DATA | Production data | with decision |\n"
    "| BD-GOVERNANCE | `AGENTS.md` | never |\n\n"
    "| ID | Rule | Loosenable |\n|---|---|---|\n"
    "| SR-REVIEW | Every ChangeSet is reviewed | with decision |\n"
)


def write(root, relpath, content):
    path = os.path.join(root, relpath)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(content)
    return path


def read(root, relpath):
    with open(os.path.join(root, relpath), encoding="utf-8") as handle:
        return handle.read()


def skill_text(name, words=20, description=None, extra=""):
    description = description or "Use when the builder wants the %s step of the loop." % name
    body = " ".join(["word"] * words)
    return "---\nname: %s\ndescription: %s\n%s---\n\n%s\n" % (name, description, extra, body)


def make_repo(root, skills=True, version="0.1.0"):
    manifest = {"name": "cessy-builder", "version": version, "description": "Test plugin."}
    write(root, ".claude-plugin/marketplace.json", json.dumps({
        "name": "cessy-plugins", "owner": {"name": "Test"},
        "plugins": [{"name": "cessy-builder", "source": "./plugins/cessy-builder"}],
    }))
    write(root, ".agents/plugins/marketplace.json", json.dumps({
        "name": "cessy-plugins",
        "plugins": [{"name": "cessy-builder", "source": {"source": "local", "path": "./plugins/cessy-builder"}}],
    }))
    write(root, PLUGIN + "/.claude-plugin/plugin.json", json.dumps(manifest))
    codex = dict(manifest, skills="./skills/", interface={"shortDescription": "Short"})
    write(root, PLUGIN + "/.codex-plugin/plugin.json", json.dumps(codex))
    write(root, PLUGIN + "/shared/kit.json", json.dumps(KIT))
    write(root, PLUGIN + "/shared/risk-and-release.md", RISK)
    write(root, PLUGIN + "/shared/contract.md", "# Contract\n\nSee [routines](routines.md).\n")
    write(root, PLUGIN + "/shared/routines.md", "# Routines\n")
    write(root, "CHANGELOG.md", "# Changelog\n\n## %s - unreleased\n" % version)
    briefs = ["# Briefs\n"]
    for name, budget in check.SKILL_BUDGETS.items():
        briefs.append("## %s\n\n- **Word budget:** %d\n" % (name, budget))
    write(root, "docs/skill-briefs.md", "\n".join(briefs))
    if skills:
        for name in check.SKILL_BUDGETS:
            write(root, PLUGIN + "/skills/%s/SKILL.md" % name, skill_text(name))


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="cessy-check-")
        self.env = {}

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def run_checks(self, allow_missing=False, require_denylist=False):
        return check.run_checks(self.root, allow_missing=allow_missing, environ=self.env,
                                require_denylist=require_denylist)

    def assertHasError(self, report, fragment):
        self.assertTrue(any(fragment in line for line in report.errors),
                        "no error containing %r in %r" % (fragment, report.errors))

    def test_valid_repository_passes(self):
        make_repo(self.root)
        report = self.run_checks()
        self.assertEqual(report.errors, [])

    def test_missing_skills_are_errors_unless_allowed(self):
        make_repo(self.root, skills=False)
        self.assertHasError(self.run_checks(), "missing")
        report = self.run_checks(allow_missing=True)
        self.assertEqual(report.errors, [])
        self.assertTrue(any("not yet written" in line for line in report.notes))

    def test_name_must_match_folder(self):
        make_repo(self.root)
        write(self.root, PLUGIN + "/skills/plan/SKILL.md", skill_text("planning"))
        self.assertHasError(self.run_checks(), "must equal the folder name")

    def test_word_budget_enforced(self):
        make_repo(self.root)
        write(self.root, PLUGIN + "/skills/review/SKILL.md", skill_text("review", words=501))
        self.assertHasError(self.run_checks(), "budget 500")

    def test_description_limits(self):
        make_repo(self.root)
        write(self.root, PLUGIN + "/skills/wiki/SKILL.md", skill_text("wiki", description="x" * 1025))
        write(self.root, PLUGIN + "/skills/dream/SKILL.md", skill_text("dream", description="Use for <dream> runs."))
        report = self.run_checks()
        self.assertHasError(report, "limit 1024")
        self.assertHasError(report, "angle brackets")

    def test_block_scalar_description_and_unportable_key(self):
        make_repo(self.root)
        text = "---\nname: steward\ndescription: >\n  Daily run that keeps\n  work moving.\ncontext: fork\n---\nbody\n"
        write(self.root, PLUGIN + "/skills/steward/SKILL.md", text)
        report = self.run_checks()
        self.assertHasError(report, "'context' is not portable")
        self.assertFalse(any("description missing" in line for line in report.errors))

    def test_unknown_skill_folder_is_error(self):
        make_repo(self.root)
        write(self.root, PLUGIN + "/skills/design/SKILL.md", skill_text("design"))
        self.assertHasError(self.run_checks(), "without a word budget")

    def test_broken_and_escaping_links(self):
        make_repo(self.root)
        write(self.root, PLUGIN + "/shared/a.md",
              "See [gone](missing.md) and [docs](../../../docs/skill-briefs.md).\n"
              "```\n[ignored](not-checked.md)\n```\nAnd `[ignored](inline.md)`.\n")
        report = self.run_checks()
        self.assertHasError(report, "'missing.md' does not resolve")
        self.assertHasError(report, "points outside the plugin folder")
        self.assertFalse(any("not-checked.md" in line or "inline.md" in line for line in report.errors))

    def test_anchors_and_quoted_section_names(self):
        make_repo(self.root)
        write(self.root, PLUGIN + "/shared/target.md",
              "# Target\n\n## Closing a write\n\n## Rounds\n\n```\n## Not a heading\n```\n")
        write(self.root, PLUGIN + "/shared/ok.md",
              "See [t](target.md#closing-a-write), [self](#ok) and \"Rounds\" in\n"
              "[target](target.md), or [target](target.md) \"Closing a write\". Say \"continue\" in [t](target.md).\n"
              "# OK\n")
        self.assertEqual(self.run_checks().errors, [])
        write(self.root, PLUGIN + "/shared/bad.md",
              "See [t](target.md#nope), the \"Not a heading\" part of [t](target.md)\n"
              "and [t](target.md) \"Missing\".\n")
        report = self.run_checks()
        self.assertHasError(report, "'target.md#nope' names a section that does not exist")
        self.assertHasError(report, "bad.md:1: 'Not a heading' names no heading")
        self.assertHasError(report, "bad.md:2: 'Missing' names no heading")

    def test_fixed_prompt_copies_are_errors(self):
        make_repo(self.root)
        prompt = "```text\nUse the cessy-builder dream skill for the Cessy project in this folder: X\n```\n"
        write(self.root, PLUGIN + "/shared/daily-run.md", "# Daily run\n\n" + prompt)
        write(self.root, PLUGIN + "/shared/other.md", "# Other\n\n```text\nFirst line\nUse the cessy-builder x\n```\n")
        self.assertEqual(self.run_checks().errors, [])
        write(self.root, PLUGIN + "/skills/steward/references/run.md", "# Run\n\n" + prompt)
        self.assertHasError(self.run_checks(), "run.md:4: copy of a fixed prompt")

    def test_long_description_is_a_note(self):
        make_repo(self.root)
        write(self.root, PLUGIN + "/skills/wiki/SKILL.md", skill_text("wiki", description="Use it. " + "x" * 520))
        report = self.run_checks()
        self.assertEqual(report.errors, [])
        self.assertTrue(any("aim for at most 500" in line for line in report.notes))

    def test_plugin_root_reference_resolves(self):
        make_repo(self.root, skills=False)
        write(self.root, PLUGIN + "/agents/reviewer.md", "Follow `${CLAUDE_PLUGIN_ROOT}/skills/review/SKILL.md`.\n")
        self.assertEqual(self.run_checks(allow_missing=True).errors, [])
        write(self.root, PLUGIN + "/agents/other.md", "Read `${CLAUDE_PLUGIN_ROOT}/shared/nope.md`.\n")
        self.assertHasError(self.run_checks(allow_missing=True), "nope.md")

    def test_manifest_version_mismatch(self):
        make_repo(self.root)
        data = json.loads(read(self.root, PLUGIN + "/.codex-plugin/plugin.json"))
        data["version"] = "0.2.0"
        write(self.root, PLUGIN + "/.codex-plugin/plugin.json", json.dumps(data))
        self.assertHasError(self.run_checks(), "version '0.2.0' differs")

    def test_changelog_needs_current_version(self):
        make_repo(self.root, version="0.3.0")
        write(self.root, "CHANGELOG.md", "# Changelog\n\n## 0.2.0\n")
        self.assertHasError(self.run_checks(), "no '## 0.3.0' entry")

    def test_budget_doc_must_match_table(self):
        make_repo(self.root)
        text = read(self.root, "docs/skill-briefs.md")
        write(self.root, "docs/skill-briefs.md", text.replace("**Word budget:** 900", "**Word budget:** 950"))
        self.assertHasError(self.run_checks(), "budget for plan is 950")

    def test_denylist_hits_without_printing_the_term(self):
        make_repo(self.root)
        write(self.root, PLUGIN + "/shared/contract.md", "Built for Examplecorp only.\n")
        denylist = write(self.root, "local-denylist.txt", "# comment\nExampleCorp\n")
        self.env = {check.DENYLIST_ENV: denylist}
        report = self.run_checks()
        self.assertHasError(report, "matches denylist term #1")
        self.assertFalse(any("examplecorp" in line.lower() for line in report.errors))

    def test_denylist_unset_is_a_note_and_missing_file_an_error(self):
        make_repo(self.root)
        report = self.run_checks()
        self.assertTrue(any("denylist scan skipped" in line for line in report.notes))
        self.env = {check.DENYLIST_ENV: os.path.join(self.root, "nope.txt")}
        self.assertHasError(self.run_checks(), "missing file")

    def test_require_denylist_makes_missing_or_empty_list_an_error(self):
        make_repo(self.root)
        self.assertHasError(self.run_checks(require_denylist=True), "denylist scan is required")
        self.env = {check.DENYLIST_ENV: write(self.root, "local-denylist.txt", "# only a comment\n")}
        self.assertHasError(self.run_checks(require_denylist=True), "denylist is empty")
        self.assertEqual(self.run_checks().errors, [])

    def test_builtin_patterns_without_denylist(self):
        make_repo(self.root)
        samples = {
            "UUID": "1f0e3b2a" + "-4c5d-4e6f-8a9b-" + "0c1d2e3f4a5b",
            "Task Run id": "wtr" + "_a1B2c3D4",
            "tenant or app id parameter": "?tenant" + "Id=acme-prod",
            "home-folder path": "/Us" + "ers/someone/project",
        }
        for index, (kind, sample) in enumerate(sorted(samples.items())):
            write(self.root, PLUGIN + "/shared/leak%d.md" % index, "See %s here.\n" % sample)
        report = self.run_checks()
        for kind, sample in samples.items():
            self.assertHasError(report, "contains a %s" % kind)
            self.assertFalse(any(sample in line for line in report.errors))
        write(self.root, PLUGIN + "/shared/ok.md", "Ids look like `wtr_...`; use `tenantId=<t>`.\n")
        for index in range(len(samples)):
            os.remove(os.path.join(self.root, PLUGIN, "shared", "leak%d.md" % index))
        self.assertEqual(self.run_checks().errors, [])

    def test_kit_rules_must_match_risk_tables(self):
        make_repo(self.root)
        kit = dict(KIT, rules=KIT["rules"] + [{"id": "SR-VERIFY", "loosenable": "with-decision"}])
        write(self.root, PLUGIN + "/shared/kit.json", json.dumps(kit))
        self.assertHasError(self.run_checks(), "SR-VERIFY is in kit.json but not in the tables")
        write(self.root, PLUGIN + "/shared/kit.json", json.dumps(KIT))
        write(self.root, PLUGIN + "/shared/risk-and-release.md", RISK.replace("| BD-DATA | Production data | with decision |", "| BD-DATA | Production data | never |"))
        self.assertHasError(self.run_checks(), "BD-DATA is 'never' in the tables but 'with-decision'")

    def test_kit_rules_shape(self):
        make_repo(self.root)
        kit = dict(KIT, rules=[{"id": "bd-data", "loosenable": "sometimes"}], routine_topic_skills=["wiki"])
        write(self.root, PLUGIN + "/shared/kit.json", json.dumps(kit))
        report = self.run_checks()
        self.assertHasError(report, "needs an id like BD-NAME")
        self.assertHasError(report, "routine_topic_skills")

    @unittest.skipUnless(hasattr(os, "symlink"), "symlinks unsupported")
    def test_symlinks_rejected(self):
        make_repo(self.root)
        os.symlink("routines.md", os.path.join(self.root, PLUGIN, "shared", "link.md"))
        self.assertHasError(self.run_checks(), "symlinks are not allowed")

    def test_cli_exit_codes(self):
        make_repo(self.root, skills=False)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check.main(["--root", self.root, "--allow-missing", "--quiet"]), 0)
            self.assertEqual(check.main(["--root", self.root, "--quiet"]), 1)


if __name__ == "__main__":
    unittest.main()
