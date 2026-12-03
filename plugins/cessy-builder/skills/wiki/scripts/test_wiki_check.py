#!/usr/bin/env python3
"""Tests for wiki_check.py: one valid fixture wiki, then one broken rule per test.

Run: python3 -m unittest discover -s <plugin root>/skills/wiki/scripts -p 'test_*.py'
"""

import contextlib
import datetime
import importlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
wiki_check = importlib.import_module("wiki_check")

KIT = wiki_check.load_kit()
KV = str(KIT["kit_version"])
TODAY = datetime.date(2026, 12, 3)
REFERENCES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references")

PAGES = {
    "log.md": """# Log

- 2026-12-02 Public help pages may now be shared by the agent. [Public help pages](decisions/2026-12-02-public-help-pages.md)
- 2026-12-01 Recorded that a room holds at most twelve people. [Room limit](decisions/2026-12-01-room-limit.md)
- 2026-11-30 Set up the project notes. [Sample project](meta/project.md)
""",
    "meta/project.md": """---
type: Project
title: Sample project
description: Who we are, what the app is for and how we work.
status: active
updated: 2026-11-30
kit_version: %(kv)s
language: en
timezone: Europe/Berlin
app_name: Room Bookings
app_id: app-sample
work_lives_in: wiki-work-log
upstream_feedback: allowed
---
# Sample project

## What this app is for
Office staff book meeting rooms.

## Who works on it
The office manager builds the app.

## Where our work lives
Work log: [Work log](../work-log.md)

## Extra risk items
- [PX-invoices] Anything that changes invoice numbers.

## Language and tone
English, informal.
""",
    "meta/runs.md": """---
type: RunLog
title: Daily runs
description: Where the daily check-in and the lessons review continue.
status: active
updated: 2026-12-02
steward_started_at: 2026-12-02T05:00:00Z
steward_last_run_date: 2026-12-02
dream_last_run_date: 2026-12-02
dream_sources_until: 2026-12-02T05:10:00Z
---
# Daily runs

## Steward runs
- 2026-12-02 | completed | resumed: - | Nothing was waiting.
- 2026-12-01 | could not finish: connection lost | resumed: - | Stopped early.

## Dream runs
- 2026-12-02 | no-pattern | - | - | next check: - | unread: -

## Patterns seen once
- 2026-12-02 | evidence | [Room limit](../decisions/2026-12-01-room-limit.md) | Empty state had no screenshot.

## Upstream reports
- 2026-12-02 | plugin observation | plan | Asked twice for the same decision. | count 1 | not sent: below threshold

## Corrections without a Task Run
- 2026-12-02 | scope | dream | The builder undid an added review question.
""",
    "work-log.md": """---
type: WorkLog
title: Work log
description: Planned and finished changes, because no board was modelled.
status: active
updated: 2026-12-02
---
# Work log

## In progress

## In review

## Ready

### W-2 Show free rooms first
Status: ready
Revision: 1
Risk class: normal: only changes the order of a list
Approved: 2026-12-02, office manager

Intent: Staff find a free room faster.
Goal: Free rooms appear at the top of the room list.
Not in scope: Booking from the list.

Acceptance scenarios:
S1 Free rooms first (chapter: Booking; evidence: browser)
  Given two rooms, one booked now
  When a staff member opens the room list
  Then the free room is shown above the booked one

Decisions: Order by name within free rooms (decided: 2026-12-02, office manager) (correction: scope, 2026-12-02, office manager)

## Backlog

## Done and cancelled
- W-1 Limit room size | done 2026-11-30 | [delivery](deliveries/2026-11-28-w-1.md)
""",
    "routines/release.md": """---
type: Routine
title: Our release routine
description: How this project makes changes live.
skill: release
kit_version: %(kv)s
status: active
updated: 2026-12-02
---
# Our release routine

## When this applies
Always.

## Our steps
None.

## Stricter rules
- [BD-DATA] Also ask before changing how room numbers are shown.
- [PX-invoices] Never release invoice changes on a Friday.

## Loosened rules
- [BD-PUBLIC] Help pages may be shared publicly without asking. Decision: [Public help pages](../decisions/2026-12-02-public-help-pages.md)

## History
- 2026-12-02 builder: help pages may be shared publicly, see the decision page.
""",
    "decisions/2026-12-01-room-limit.md": """---
type: Decision
title: Room limit
description: How many people a room may hold.
status: active
updated: 2026-12-01
decided_on: 2026-12-01
decided_by: office manager
---
# Room limit

A room holds at most twelve people (decided: 2026-12-01, office manager).
Today the app allows any number (observed: room list, 2026-12-01).
""",
    "decisions/2026-12-02-public-help-pages.md": """---
type: Decision
title: Public help pages
description: Why the agent may share help pages publicly.
status: active
updated: 2026-12-02
decided_on: 2026-12-02
decided_by: office manager
loosens: BD-PUBLIC
---
# Public help pages

Help pages hold no personal data, so sharing them needs no extra question.
""",
    "questions/booking-overlap.md": """---
type: Question
title: Overlapping bookings
description: Whether two bookings may overlap by a few minutes.
status: open
updated: 2026-12-01
raised_on: 2026-12-01
---
# Overlapping bookings

Unclear whether a five-minute overlap is fine (open).
""",
    "deliveries/2026-11-28-w-1.md": """---
type: Delivery
title: Rooms have a size limit
description: Delivery record for the room size limit.
status: released
updated: 2026-11-30
work_item: W-1
task_run: tr-sample-1
workspace: ws-sample-1
changeset: cs-sample-1
risk_class: normal
review: approved
released_on: 2026-11-30
released_by: agent
release: rel-sample-2
previous_release: rel-sample-1
rollback_release:
---
# Rooms have a size limit

## What changed for the business
A booking above twelve people is refused.

## Work item
W-1 Limit room size, revision 1.

## How it was checked
- S1 met (observed: workspace preview, 2026-11-29)

## Decisions made during delivery
Nothing.

## Way back
Return to the version from 2026-11-28 in one step; bookings made since stay.
""",
}


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


class WikiTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.wiki = os.path.join(self.tmp, "docs", "wiki")
        for rel, text in PAGES.items():
            write(self.wiki, rel, text % {"kv": KV} if "%(kv)s" in text else text)
        self.reindex()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    # helpers

    def reset(self):
        self.tearDown()
        self.setUp()

    def reindex(self):
        pages = wiki_check.index_pages(wiki_check.collect(self.wiki))
        write(self.wiki, "index.md", wiki_check.build_index(pages))

    def read(self, rel):
        with open(os.path.join(self.wiki, rel), encoding="utf-8") as handle:
            return handle.read()

    def edit(self, rel, old, new, reindex=True):
        text = self.read(rel)
        self.assertIn(old, text, "fixture text not found in %s" % rel)
        write(self.wiki, rel, text.replace(old, new, 1))
        if reindex:
            self.reindex()

    def findings(self, kit=KIT, today=TODAY):
        return wiki_check.check_wiki(self.wiki, kit, today)

    def assertFinding(self, level, code, path=None, contains=None, kit=KIT, today=TODAY):
        found = self.findings(kit, today)
        for finding in found:
            if finding.level == level and finding.code == code and (path is None or finding.path == path) \
                    and (contains is None or contains in finding.message):
                return finding
        self.fail("no %s %s %s %r in:\n%s" % (level, code, path, contains,
                                               "\n".join(wiki_check.format_finding(f) for f in found)))

    def assertError(self, code, path=None, contains=None, **kwargs):
        return self.assertFinding(wiki_check.ERROR, code, path, contains, **kwargs)

    def assertNotice(self, code, path=None, contains=None, **kwargs):
        return self.assertFinding(wiki_check.NOTICE, code, path, contains, **kwargs)

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = wiki_check.main(list(args))
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue(), err.getvalue()


class ValidWikiTest(WikiTestCase):
    def test_fixture_is_clean(self):
        self.assertEqual([wiki_check.format_finding(f) for f in self.findings()], [])

    def test_cli_exit_zero_and_index_is_idempotent(self):
        code, out, _err = self.run_cli("check", self.wiki, "--today", "2026-12-03")
        self.assertEqual((code, out), (0, ""))
        before = self.read("index.md")
        self.assertEqual(self.run_cli("index", self.wiki, "--write")[0], 0)
        self.assertEqual(self.read("index.md"), before)

    def test_index_lists_deliveries_newest_first_and_marks_status(self):
        write(self.wiki, "deliveries/2026-12-03-w-2.md", PAGES["deliveries/2026-11-28-w-1.md"]
              .replace("W-1", "W-2").replace("tr-sample-1", "tr-sample-2").replace("status: released", "status: in-progress"))
        code, out, _err = self.run_cli("index", self.wiki)
        self.assertEqual(code, 0)
        self.assertLess(out.index("2026-12-03-w-2.md"), out.index("2026-11-28-w-1.md"))
        self.assertIn("(in-progress)", out)
        self.assertIn("(open): Whether two bookings", out)


class CliTest(WikiTestCase):
    def test_errors_exit_one_with_finding_lines(self):
        os.remove(os.path.join(self.wiki, "meta", "runs.md"))
        code, out, err = self.run_cli("check", self.wiki, "--today", "2026-12-03")
        self.assertEqual(code, 1)
        for line in out.strip().split("\n"):
            self.assertRegex(line, r"^(ERROR|NOTICE) [a-z-]+ \S+: .+$")
        self.assertIn("error(s)", err)

    def test_notices_only_exit_zero(self):
        self.edit("decisions/2026-12-01-room-limit.md", "decided_by: office manager", "decided_by: office manager\nreview_by: 2026-12-01")
        code, out, _err = self.run_cli("check", self.wiki, "--today", "2026-12-03")
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("NOTICE stale"))

    def test_non_utf8_console_does_not_crash(self):
        self.edit("questions/booking-overlap.md", "title: Overlapping bookings", "title: Bookings \u2192 overlap \u2265 5 min")
        env = dict(os.environ, PYTHONIOENCODING="cp1252")
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "wiki_check.py")
        for args in (["index", self.wiki], ["check", self.wiki, "--today", "2026-12-03"]):
            result = subprocess.run([sys.executable, script] + args, env=env, capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8", "replace"))
            self.assertNotIn(b"Traceback", result.stderr)
        self.assertIn("\u2192".encode("utf-8"), subprocess.run([sys.executable, script, "index", self.wiki], env=env,
                                                              capture_output=True).stdout)

    def test_usage_errors_exit_two(self):
        self.assertEqual(self.run_cli("check", os.path.join(self.tmp, "missing"))[0], 2)
        self.assertEqual(self.run_cli("check", self.wiki, "--today", "03.12.2026")[0], 2)
        self.assertEqual(self.run_cli()[0], 2)
        self.assertEqual(self.run_cli("frobnicate", self.wiki)[0], 2)


class StructureTest(WikiTestCase):  # check 1
    def test_required_page_missing(self):
        os.remove(os.path.join(self.wiki, "meta", "runs.md"))
        self.reindex()
        self.assertError("structure", "meta/runs.md", "missing")

    def test_unknown_folder_and_nested_folder(self):
        write(self.wiki, "drafts/x.md", "x")
        write(self.wiki, "topics/old/x.md", "x")
        self.assertError("structure", "drafts/")
        self.assertError("structure", "topics/old/")

    def test_non_markdown_file_and_stray_page(self):
        write(self.wiki, "decisions/contract.pdf", "x")
        write(self.wiki, "notes.md", "x")
        write(self.wiki, "meta/other.md", "x")
        self.assertError("structure", "decisions/contract.pdf")
        self.assertError("structure", "notes.md")
        self.assertError("structure", "meta/other.md")

    def test_hidden_files_and_folders_are_errors(self):
        write(self.wiki, ".env", "x")
        write(self.wiki, "topics/.notes.md", "x")
        write(self.wiki, ".obsidian/app.json", "{}")
        write(self.wiki, "decisions/.drafts/x.md", "x")
        self.assertError("structure", ".env", "hidden file")
        self.assertError("structure", "topics/.notes.md", "hidden file")
        self.assertError("structure", ".obsidian/", "hidden folder")
        self.assertError("structure", "decisions/.drafts/", "hidden folder")

    def test_wrong_type_for_folder(self):
        self.edit("questions/booking-overlap.md", "type: Question", "type: Decision")
        self.assertError("structure", "questions/booking-overlap.md", "type must be Question")

    def test_missing_front_matter(self):
        write(self.wiki, "topics/glossary.md", "# Glossary\n")
        self.reindex()
        self.assertError("front-matter", "topics/glossary.md")


class FrontMatterTest(WikiTestCase):  # check 2
    def test_nested_value(self):
        self.edit("decisions/2026-12-01-room-limit.md", "decided_by: office manager", "decided_by:\n  - office manager")
        self.assertError("front-matter", "decisions/2026-12-01-room-limit.md", "nested")

    def test_duplicate_key(self):
        self.edit("decisions/2026-12-01-room-limit.md", "status: active", "status: active\nstatus: active")
        self.assertError("front-matter", "decisions/2026-12-01-room-limit.md", "duplicate")

    def test_missing_required_key(self):
        self.edit("decisions/2026-12-01-room-limit.md", "decided_by: office manager\n", "")
        self.assertError("front-matter", "decisions/2026-12-01-room-limit.md", "decided_by")

    def test_enum_value(self):
        self.edit("questions/booking-overlap.md", "status: open", "status: waiting")
        self.assertError("front-matter", "questions/booking-overlap.md", "status")
        self.edit("meta/project.md", "work_lives_in: wiki-work-log", "work_lives_in: spreadsheet")
        self.assertError("front-matter", "meta/project.md", "work_lives_in")

    def test_dates_and_timezone(self):
        self.edit("decisions/2026-12-01-room-limit.md", "decided_on: 2026-12-01", "decided_on: 1.12.2026")
        self.assertError("front-matter", "decisions/2026-12-01-room-limit.md", "decided_on")
        self.edit("meta/project.md", "timezone: Europe/Berlin", "timezone: CET+1 summer")
        self.assertError("front-matter", "meta/project.md", "timezone")

    def test_closed_question_needs_answer(self):
        self.edit("questions/booking-overlap.md", "status: open", "status: closed")
        self.assertError("front-matter", "questions/booking-overlap.md", "answered_by")
        self.edit("questions/booking-overlap.md", "raised_on:", "answered_by: ../decisions/none.md\nraised_on:")
        self.assertError("link", "questions/booking-overlap.md", "answered_by")

    def test_placeholder_left(self):
        self.edit("decisions/2026-12-01-room-limit.md", "twelve people", "{{number}} people")
        self.assertError("placeholder", "decisions/2026-12-01-room-limit.md", "{{number}}")


class IndexTest(WikiTestCase):  # check 3
    def test_index_out_of_date(self):
        self.edit("decisions/2026-12-01-room-limit.md", "title: Room limit", "title: Room size limit", reindex=False)
        self.assertError("index", "index.md")
        self.assertEqual(self.run_cli("index", self.wiki, "--write")[0], 0)
        self.assertEqual(self.findings(), [])


class LinkTest(WikiTestCase):  # check 4
    def test_dead_and_absolute_links(self):
        self.edit("decisions/2026-12-01-room-limit.md", "twelve people", "twelve people, see [rules](../topics/rules.md)")
        self.assertError("link", "decisions/2026-12-01-room-limit.md", "does not resolve")
        self.edit("decisions/2026-12-01-room-limit.md", "[rules](../topics/rules.md)", "[rules](/tmp/rules.md)")
        self.assertError("link", "decisions/2026-12-01-room-limit.md", "absolute")

    def test_external_links_anchors_and_code_are_ignored(self):
        self.edit("decisions/2026-12-01-room-limit.md", "twelve people",
                  "twelve people ([help](https://example.org/help), [top](#room-limit), `[x](nowhere.md)`)")
        self.assertEqual(self.findings(), [])


class KitVersionTest(WikiTestCase):  # check 5
    def test_project_newer_than_plugin(self):
        self.edit("meta/project.md", "kit_version: %s" % KV, "kit_version: %d" % (int(KV) + 1))
        self.assertError("kit-version", "meta/project.md", "update the plugin")

    def test_project_older_and_routine_older(self):
        newer = dict(KIT, kit_version=int(KV) + 1)
        self.assertNotice("kit-version", "meta/project.md", "propose the migration", kit=newer)
        self.edit("meta/project.md", "kit_version: %s" % KV, "kit_version: %d" % (int(KV) + 1))
        self.assertNotice("kit-version", "routines/release.md", "written for kit version", kit=newer)
        oldest = dict(KIT, kit_version=int(KV) + 2, min_supported_kit_version=int(KV) + 2)
        self.assertNotice("kit-version", "meta/project.md", "below the oldest supported", kit=oldest)


class RoutineTest(WikiTestCase):  # check 6
    def test_file_name_not_allowed(self):
        os.rename(os.path.join(self.wiki, "routines", "release.md"), os.path.join(self.wiki, "routines", "release-weekend.md"))
        self.reindex()
        self.assertError("routine", "routines/release-weekend.md", "file name")

    def test_topic_routine_allowed_for_topic_skill(self):
        write(self.wiki, "routines/steward-error-watch.md", self.read("routines/release.md").replace("skill: release", "skill: steward"))
        self.reindex()
        self.assertEqual(self.findings(), [])

    def test_skill_mismatch(self):
        self.edit("routines/release.md", "skill: release", "skill: deliver")
        self.assertError("routine", "routines/release.md", "does not match")

    def test_headings_order_and_empty_section(self):
        self.edit("routines/release.md", "## Our steps\nNone.\n\n## Stricter rules", "## Stricter rules")
        self.assertError("routine", "routines/release.md", "exactly these")
        self.reset()
        self.edit("routines/release.md", "## Our steps\nNone.\n", "## Our steps\n")
        self.assertError("routine", "routines/release.md", "empty")

    def test_history_line_format_and_order(self):
        self.edit("routines/release.md", "- 2026-12-02 builder: help", "- 2026-12-02 builder said help")
        self.assertError("routine", "routines/release.md", "<who>: <what changed>")
        self.reset()
        self.edit("routines/release.md", "- 2026-12-02 builder: help pages may be shared publicly, see the decision page.",
                  "- 2026-11-01 builder: created.\n- 2026-12-02 builder: help pages may be shared.")
        self.assertError("routine", "routines/release.md", "newest first")

    def test_history_line_needs_date(self):
        self.edit("routines/release.md", "- 2026-12-02 builder:", "- yesterday builder:")
        self.assertError("routine", "routines/release.md", "History line")


class LooseningTest(WikiTestCase):  # check 7
    PATH = "routines/release.md"
    LINK = "Decision: [Public help pages](../decisions/2026-12-02-public-help-pages.md)"

    def test_loosening_without_decision_link_is_rejected(self):
        self.edit(self.PATH, " " + self.LINK, "")
        self.assertError("loosening", self.PATH, "must link its decision page")

    def test_decision_page_must_match(self):
        self.edit("decisions/2026-12-02-public-help-pages.md", "loosens: BD-PUBLIC", "loosens: BD-DATA")
        self.assertError("loosening", self.PATH, "loosens: BD-PUBLIC")

    def test_linked_decision_missing(self):
        self.edit(self.PATH, "2026-12-02-public-help-pages.md)", "2026-12-09-gone.md)")
        self.assertError("loosening", self.PATH, "does not exist")

    def test_rule_that_can_never_be_loosened(self):
        self.edit(self.PATH, "- [BD-PUBLIC] Help", "- [SR-WAYBACK] Help")
        self.assertError("loosening", self.PATH, "can never be loosened")

    def test_bullet_without_rule_id_and_stray_text(self):
        self.edit(self.PATH, "- [BD-PUBLIC] Help", "- Help")
        self.assertError("loosening", self.PATH, "start with the rule ID")
        self.reset()
        self.edit(self.PATH, "## History", "We also skip things.\n\n## History")
        self.assertError("loosening", self.PATH, "only declaration bullets")

    def test_bracketed_ids_in_wrong_sections(self):
        self.edit(self.PATH, "## Our steps\nNone.", "## Our steps\n- Ask the builder [BD-MONEY] first.")
        self.assertError("loosening", self.PATH, "only allowed under")
        self.reset()
        self.edit(self.PATH, "[BD-DATA] Also", "[BD-NOPE] Also")
        self.assertError("loosening", self.PATH, "unknown rule ID BD-NOPE")

    def test_one_rule_id_per_declaration(self):
        for bullet in ("- [BD-PUBLIC] [SR-EVIDENCE] [SR-WAYBACK] Help",
                       "- [BD-PUBLIC][BD-GOVERNANCE] Help",
                       "- [BD-PUBLIC] [BD-DATA] Help"):
            self.edit(self.PATH, "- [BD-PUBLIC] Help", bullet)
            self.assertError("loosening", self.PATH, "one rule ID per declaration")
            self.reset()
        self.edit(self.PATH, "(../decisions/2026-12-02-public-help-pages.md)\n",
                  "(../decisions/2026-12-02-public-help-pages.md)\n  - [SR-WAYBACK] No capture before release.\n")
        self.assertError("loosening", self.PATH, "SR-WAYBACK can never be loosened")
        self.assertError("loosening", self.PATH, "one rule ID per declaration")

    def test_scope_text_cannot_name_other_rules_without_brackets(self):
        self.edit(self.PATH, "- [BD-PUBLIC] Help pages may be shared publicly without asking.",
                  "- [BD-PUBLIC] Help pages may be shared publicly, also without capturing the live version "
                  "(SR-WAYBACK) and without the live check (SR-VERIFY).")
        self.assertError("loosening", self.PATH, "SR-WAYBACK can never be loosened")
        self.assertError("loosening", self.PATH, "BD-PUBLIC also names SR-WAYBACK, SR-VERIFY")
        self.reset()
        self.edit(self.PATH, "without asking.", "without asking, as BD-PUBLIC allows; also for PX-invoices.")
        self.assertError("loosening", self.PATH, "also names PX-invoices")
        self.reset()
        self.edit(self.PATH, "without asking.", "without asking (BD-PUBLIC only).")
        self.assertEqual(self.findings(), [])

    def test_routine_preamble_holds_only_the_title(self):
        self.edit(self.PATH, "# Our release routine\n",
                  "# Our release routine\n- [SR-WAYBACK] The live version need not be captured first.\n")
        self.assertError("loosening", self.PATH, "SR-WAYBACK")
        self.assertError("routine", self.PATH, "only the title line")
        self.reset()
        self.edit(self.PATH, "# Our release routine\n", "# Our release routine\nWe release on Fridays.\n")
        self.assertError("routine", self.PATH, "only the title line")

    def test_code_cannot_hide_a_loosening(self):
        self.edit(self.PATH, "- [BD-PUBLIC] Help pages may be shared publicly without asking. " + self.LINK,
                  "None.\n```\n- [SR-REVIEW] Skip the second check.\n```")
        self.assertError("loosening", self.PATH, "no code blocks")
        self.reset()
        self.edit(self.PATH, "## Our steps\nNone.", "## Our steps\n- Follow `[SR-REVIEW]` only for big changes.")
        self.assertError("loosening", self.PATH, "SR-REVIEW")

    def test_loosening_phrase_on_other_pages_is_a_notice(self):
        self.edit("meta/project.md", "Office staff book meeting rooms.",
                  "Office staff book meeting rooms. The agent may put fixes directly live.")
        self.assertNotice("loosening", "meta/project.md", "directly live")
        self.edit("decisions/2026-12-01-room-limit.md", "twelve people (decided", "twelve people, changed without review (decided")
        self.assertNotice("loosening", "decisions/2026-12-01-room-limit.md", "without review")
        self.edit("decisions/2026-12-02-public-help-pages.md", "needs no extra question.", "is fine without asking.")
        self.assertFalse([f for f in self.findings() if f.path == "decisions/2026-12-02-public-help-pages.md"])

    def test_project_root_files_stay_thin(self):
        root = os.path.dirname(os.path.dirname(self.wiki))
        write(root, "AGENTS.md", "# Sample\n\nOffice rooms.\n\nUse the cessy-builder skills for all work on this app.\n\n"
              "- Project identity and settings: `docs/wiki/meta/project.md`\n- How this project works: `docs/wiki/routines/`\n")
        write(root, "CLAUDE.md", "@AGENTS.md\n")
        self.assertEqual(self.findings(), [])
        write(root, "AGENTS.md", self.read("../../AGENTS.md") + "\n## Workflow\nRelease small fixes directly live.\n")
        write(root, "CLAUDE.md", "@AGENTS.md\nAlways skip the check for text changes.\n")
        self.assertNotice("project", "../../AGENTS.md", "thin pointer")
        self.assertNotice("loosening", "../../AGENTS.md", "directly live")
        self.assertNotice("project", "../../CLAUDE.md", "@AGENTS.md")
        self.assertNotice("loosening", "../../CLAUDE.md", "skip the check")

    def test_loosening_phrase_outside_section_is_a_notice(self):
        self.edit(self.PATH, "## Our steps\nNone.", "## Our steps\n- Make small text fixes directly live.")
        notice = self.assertNotice("loosening", self.PATH, "directly live")
        self.assertFalse([f for f in self.findings() if f.level == wiki_check.ERROR], notice)

    def test_decision_with_invalid_loosens_value(self):
        self.edit("decisions/2026-12-01-room-limit.md", "decided_by: office manager", "decided_by: office manager\nloosens: BD-GOVERNANCE")
        self.assertError("decision", "decisions/2026-12-01-room-limit.md", "can be loosened")


class ProjectTest(WikiTestCase):  # check 8
    BOARD = ("Create item: CreateWorkItem\nMove item: MoveWorkItem\nUpdate item: UpdateWorkItem\n"
             "List: WorkItemBoard\nStatus values: Idea=backlog, Next=ready, Doing=in-progress, Check=in-review, "
             "Done=done, Dropped=cancelled")

    def to_board(self, lines):
        self.edit("meta/project.md", "work_lives_in: wiki-work-log", "work_lives_in: cessy-board")
        self.edit("meta/project.md", "Work log: [Work log](../work-log.md)", lines)
        os.remove(os.path.join(self.wiki, "work-log.md"))
        self.reindex()

    def test_board_lines_complete(self):
        self.to_board(self.BOARD)
        self.assertEqual(self.findings(), [])

    def test_board_line_missing_or_bad_status(self):
        self.to_board(self.BOARD.replace("Update item: UpdateWorkItem\n", ""))
        self.assertError("project", "meta/project.md", "'Update item: ...' is missing")
        self.reset()
        self.to_board(self.BOARD.replace("Done=done", "Done=finished"))
        self.assertError("project", "meta/project.md", "Done=finished")

    def test_work_log_presence_follows_mode(self):
        os.remove(os.path.join(self.wiki, "work-log.md"))
        self.edit("meta/project.md", "Work log: [Work log](../work-log.md)", "Work log.")
        self.reindex()
        self.assertError("project", "work-log.md", "missing")
        self.reset()
        self.edit("meta/project.md", "work_lives_in: wiki-work-log", "work_lives_in: cessy-board")
        self.assertError("project", "work-log.md", "must not exist")

    def test_extra_risk_items_need_px_ids(self):
        self.edit("meta/project.md", "- [PX-invoices]", "- [Invoices]")
        self.assertError("project", "meta/project.md", "[PX-<slug>]")

    def test_required_sections(self):
        self.edit("meta/project.md", "## Language and tone\nEnglish, informal.\n", "")
        self.assertError("project", "meta/project.md", "Language and tone")

    def test_work_log_format(self):
        self.edit("work-log.md", "Status: ready", "Status: in-progress")
        self.assertError("work-log", "work-log.md", "Status line")
        self.reset()
        self.edit("work-log.md", "| [delivery](deliveries/2026-11-28-w-1.md)", "")
        self.assertError("work-log", "work-log.md")
        self.reset()
        self.edit("work-log.md", "## Backlog\n", "## Backlog\n\n### W-1 Again\nStatus: backlog\n")
        self.assertError("work-log", "work-log.md", "appears twice")
        self.reset()
        self.edit("work-log.md", "## In review\n", "")
        self.assertError("work-log", "work-log.md", "exactly these")
        self.reset()
        self.edit("work-log.md", "| [delivery](deliveries/2026-11-28-w-1.md)", "| [notes](questions/booking-overlap.md)")
        self.assertError("work-log", "work-log.md", "W-1: a done item links")

    def test_program_and_spike_done_lines(self):
        self.edit("work-log.md", "- W-1 Limit room size", "- W-5 Rooms program | done 2026-12-02 | sub-items W-1, W-3\n"
                  "- W-4 Can rooms be shared? | done 2026-12-01 | [decision](decisions/2026-12-01-room-limit.md)\n"
                  "- W-3 Room photos | cancelled 2026-11-30 | not needed\n- W-1 Limit room size")
        self.assertEqual(self.findings(), [])
        self.edit("work-log.md", "sub-items W-1, W-3", "sub-items W-1 and W-3")
        self.assertError("work-log", "work-log.md", "W-5: a done item links")


class DecisionTest(WikiTestCase):  # check 9
    PATH = "decisions/2026-12-01-room-limit.md"

    def test_superseded_needs_existing_successor(self):
        self.edit(self.PATH, "status: active", "status: superseded")
        self.assertError("decision", self.PATH, "needs superseded_by")
        self.edit(self.PATH, "status: superseded", "status: superseded\nsuperseded_by: 2026-12-09-gone.md")
        self.assertError("decision", self.PATH, "another existing decision")

    def test_front_matter_link_must_be_a_plain_path(self):
        self.edit(self.PATH, "status: active", "status: superseded\nsuperseded_by: [New](2026-12-02-public-help-pages.md)")
        self.assertError("front-matter", self.PATH, "superseded_by")

    def test_superseded_with_valid_successor(self):
        self.edit(self.PATH, "status: active", "status: superseded\nsuperseded_by: 2026-12-02-public-help-pages.md")
        self.assertEqual(self.findings(), [])

    def test_file_name_needs_date(self):
        os.rename(os.path.join(self.wiki, self.PATH), os.path.join(self.wiki, "decisions", "room-limit.md"))
        self.edit("log.md", "decisions/2026-12-01-room-limit.md", "decisions/room-limit.md")
        self.edit("meta/runs.md", "decisions/2026-12-01-room-limit.md", "decisions/room-limit.md")
        self.assertError("decision", "decisions/room-limit.md", "file name")


class DeliveryTest(WikiTestCase):  # check 10
    PATH = "deliveries/2026-11-28-w-1.md"

    def test_released_needs_release_fields_and_way_back(self):
        self.edit(self.PATH, "previous_release: rel-sample-1", "previous_release:")
        self.assertError("delivery", self.PATH, "previous_release")
        self.reset()
        self.edit(self.PATH, "Return to the version from 2026-11-28 in one step; bookings made since stay.", "None.")
        self.assertError("delivery", self.PATH, "Way back")

    def test_release_without_verdict_needs_declared_review_decision(self):
        path = "deliveries/2026-11-28-w-1.md"
        self.edit(path, "review: approved", "review:")
        self.assertError("delivery", path, "SR-REVIEW decision page")
        self.edit("decisions/2026-12-02-public-help-pages.md", "loosens: BD-PUBLIC", "loosens: SR-REVIEW")
        self.edit("routines/release.md", "- [BD-PUBLIC] Help", "- [SR-REVIEW] Help")
        self.edit(path, "## Decisions made during delivery\nNothing.",
                  "## Decisions made during delivery\nNo second check: [Public help pages](../decisions/2026-12-02-public-help-pages.md)")
        self.assertEqual(self.findings(), [])

    def test_rolled_back_needs_rollback_release(self):
        self.edit(self.PATH, "status: released", "status: rolled-back")
        self.assertError("delivery", self.PATH, "rollback_release")

    def test_same_task_run_twice(self):
        write(self.wiki, "deliveries/2026-12-03-w-2.md", PAGES[self.PATH].replace("W-1", "W-2"))
        self.reindex()
        self.assertError("delivery", "deliveries/2026-12-03-w-2.md", "same task_run")

    def test_file_name_and_values(self):
        self.edit(self.PATH, "work_item: W-1", "work_item: W-3")
        self.assertError("delivery", self.PATH, "file name")
        self.reset()
        self.edit(self.PATH, "review: approved", "review: fine")
        self.assertError("delivery", self.PATH, "review must be")
        self.reset()
        self.edit(self.PATH, "## Decisions made during delivery\nNothing.\n\n", "")
        self.assertError("delivery", self.PATH, "Decisions made during delivery")


class RunStateTest(WikiTestCase):  # check 11
    PATH = "meta/runs.md"

    def test_key_formats(self):
        self.edit(self.PATH, "steward_started_at: 2026-12-02T05:00:00Z", "steward_started_at: 2026-12-02 06:00")
        self.assertError("run-state", self.PATH, "steward_started_at")
        self.reset()
        self.edit(self.PATH, "dream_last_run_date: 2026-12-02\n", "")
        self.assertError("run-state", self.PATH, "dream_last_run_date")

    def test_empty_keys_allowed_before_first_run(self):
        for key in ("steward_started_at: 2026-12-02T05:00:00Z", "dream_sources_until: 2026-12-02T05:10:00Z"):
            self.edit(self.PATH, key, key.split(" ")[0])
        self.assertEqual(self.findings(), [])

    def test_line_formats(self):
        self.edit(self.PATH, "| completed |", "| done |")
        self.assertError("run-state", self.PATH, "completed")
        self.reset()
        self.edit(self.PATH, "| scope | dream |", "| scope |")
        self.assertError("run-state", self.PATH, "4 fields")
        self.reset()
        self.edit(self.PATH, "| count 1 |", "| twice |")
        self.assertError("run-state", self.PATH, "count")
        self.reset()
        self.edit(self.PATH, "| evidence |", "| typo |")
        self.assertError("run-state", self.PATH, "unknown category")

    DREAM = "- 2026-12-02 | no-pattern | - | - | next check: - | unread: -"

    def test_dream_line_states_and_pattern_field(self):
        good = ("- 2026-12-02 | failed: connection lost | - | - | next check: - | unread: Task Runs",
                "- 2026-12-02 | failed: wiki check failed | empty lists lack an example (3) | - | next check: - | unread: -",
                "- 2026-12-02 | no-pattern | summaries use technical terms (2), already covered | - | next check: - | unread: -",
                "- 2026-12-02 | no-pattern | board order unclear (2), proposed to the builder | - | next check: - | unread: -",
                "- 2026-12-02 | no-pattern | slow previews (4), reported upstream only | - | next check: - | unread: local chats",
                "- 2026-12-02 | change | empty lists lack an example (2) | [Our release routine](../routines/release.md) | "
                "next check: two list changes | unread: -")
        for line in good:
            self.edit(self.PATH, self.DREAM, line)
            self.assertEqual(self.findings(), [], line)
            self.reset()
        bad = (("- 2026-12-02 | failed | - | - | next check: - | unread: -", "failed: <reason>"),
               ("- 2026-12-02 | no-pattern | board order unclear | - | next check: - | unread: -", "<pattern> (<n>)"),
               ("- 2026-12-02 | no-pattern | board order unclear (2) | - | next check: - | unread: -", "ends with"),
               ("- 2026-12-02 | no-pattern | board order (2), ignored | - | next check: - | unread: -", "<pattern> (<n>)"),
               ("- 2026-12-02 | change | board order (2), already covered | - | next check: - | unread: -", "only no-pattern"),
               ("- 2026-12-02 | change | board order (2) | - | next check: - | unread: -", "links the changed page"),
               ("- 2026-12-02 | change | - | [x](../routines/release.md) | next check: - | unread: -", "names its pattern"))
        for line, message in bad:
            self.edit(self.PATH, self.DREAM, line)
            self.assertError("run-state", self.PATH, message)
            self.reset()

    def test_newest_first_and_sections(self):
        self.edit(self.PATH, "- 2026-12-01 | could not finish", "- 2026-12-05 | could not finish")
        self.assertError("run-state", self.PATH, "newest first")
        self.reset()
        self.edit(self.PATH, "## Upstream reports", "## Reports")
        self.assertError("run-state", self.PATH, "exactly these")


class EvidenceTest(WikiTestCase):  # check 12
    PATH = "decisions/2026-12-01-room-limit.md"

    def test_observed_needs_tool_and_date(self):
        self.edit(self.PATH, "(observed: room list, 2026-12-01)", "(observed: room list)")
        self.assertError("evidence", self.PATH, "observed")

    def test_decided_needs_date_and_person(self):
        self.edit(self.PATH, "(decided: 2026-12-01, office manager)", "(decided: office manager)")
        self.assertError("evidence", self.PATH, "decided")

    def test_correction_needs_category_date_person(self):
        self.edit("work-log.md", "(correction: scope, 2026-12-02, office manager)", "(correction: wrong order)")
        self.assertError("evidence", "work-log.md", "correction")
        self.reset()
        self.edit("work-log.md", "(correction: scope,", "(correction: taste,")
        self.assertError("evidence", "work-log.md", "correction")


class LogTest(WikiTestCase):  # check 13
    def test_entry_without_link_or_too_long_is_a_notice(self):
        self.edit("log.md", "- 2026-11-30 Set up the project notes. [Sample project](meta/project.md)",
                  "- 2026-11-30 Set up the project notes. One. Two. Three.\n- 2026-11-29 No link here.")
        self.assertNotice("log", "log.md", "at most three sentences")
        self.assertNotice("log", "log.md", "ends with a link")
        self.assertFalse([f for f in self.findings() if f.level == wiki_check.ERROR])

    def test_entry_order_and_date(self):
        self.edit("log.md", "- 2026-11-30 Set up", "- 2026-12-30 Set up")
        self.assertNotice("log", "log.md", "newest first")
        self.edit("log.md", "- 2026-12-30 Set up", "- yesterday Set up")
        self.assertNotice("log", "log.md", "starts with")


class StaleTest(WikiTestCase):  # check 14
    def test_review_by_passed(self):
        self.edit("decisions/2026-12-01-room-limit.md", "decided_by: office manager", "decided_by: office manager\nreview_by: 2026-12-02")
        self.assertNotice("stale", "decisions/2026-12-01-room-limit.md", "review_by")

    def test_delivery_in_progress_too_long(self):
        self.edit("deliveries/2026-11-28-w-1.md", "status: released", "status: in-progress")
        self.assertEqual(self.findings(today=datetime.date(2026, 12, 14)), [])
        self.assertNotice("stale", "deliveries/2026-11-28-w-1.md", "in progress", today=datetime.date(2026, 12, 15))

    def test_question_open_too_long(self):
        self.assertNotice("stale", "questions/booking-overlap.md", "open", today=datetime.date(2027, 1, 1))

    def test_page_too_long(self):
        self.edit("decisions/2026-12-01-room-limit.md", "twelve people", "twelve people. " + "word " * 1500)
        self.assertNotice("stale", "decisions/2026-12-01-room-limit.md", "words")


class SecretTest(WikiTestCase):  # check 15
    PATH = "decisions/2026-12-01-room-limit.md"

    def test_secret_like_values_are_errors(self):
        self.edit(self.PATH, "twelve people", "twelve people. Password: " + "x7" * 6)
        finding = self.assertError("secret", self.PATH)
        self.assertNotIn("x7x7", finding.message)
        self.assertEqual(self.run_cli("check", self.wiki, "--today", "2026-12-03")[0], 1)
        self.reset()
        self.edit(self.PATH, "twelve people", "twelve people. Passwort: Sommer" + "2026!")
        self.assertError("secret", self.PATH, "password")
        self.reset()
        self.edit(self.PATH, "twelve people", "twelve people " + "AKIA" + "Q" * 16)
        self.assertError("secret", self.PATH, "access key")

    def test_tokens(self):
        jwt = "eyJ" + "hbGciOiJIUzI1NiJ9" + "." + "eyJzdWIiOiJ4In0" + "." + "c2lnbmF0dXJl"
        for value, kind in ((jwt, "signed token"), ("ces-design-rest_" + jwt, "Cessy token")):
            self.edit(self.PATH, "twelve people", "twelve people " + value)
            self.assertError("secret", self.PATH, kind)
            self.reset()


    def test_files_that_are_not_pages_are_scanned(self):
        key = "sk-" + "A1b2" * 6
        for rel in (".env", ".obsidian/plugins.json", "decisions/notes.txt", "drafts/x.md", "meta/other.md"):
            write(self.wiki, rel, "OPENAI=" + key + "\n")
            finding = self.assertError("secret", rel, "API key")
            self.assertNotIn(key, finding.message)
            self.reset()
        with open(os.path.join(self.wiki, "decisions", "scan.pdf"), "wb") as handle:
            handle.write(b"%PDF\xff\xfe\x00\n" + key.encode() + b"\n")
        self.assertError("secret", "decisions/scan.pdf", "line 2")

    def test_project_root_files_are_scanned(self):
        root = os.path.dirname(os.path.dirname(self.wiki))
        write(root, "AGENTS.md", "# Sample\n\nToken: " + "ghp_" + "x" * 30 + "\n")
        write(root, "CLAUDE.md", "@AGENTS.md\npassword: hunter2hunter2\n")
        self.assertError("secret", "../../AGENTS.md", "access token")
        self.assertError("secret", "../../CLAUDE.md", "line 2")


class TemplateTest(unittest.TestCase):
    """The templates the wiki skill copies must yield valid pages once filled."""

    def templates(self):
        for directory, _dirs, files in os.walk(REFERENCES):
            for name in files:
                if name.endswith(".md") and os.path.basename(directory) in ("pages", "routines"):
                    path = os.path.join(directory, name)
                    with open(path, encoding="utf-8") as handle:
                        yield os.path.basename(directory), name, handle.read()

    def test_templates_exist(self):
        kinds = {(kind, name) for kind, name, _text in self.templates()}
        for skill in wiki_check.ROUTINE_SKILLS:
            self.assertIn(("routines", skill + ".md"), kinds)
        for page in ("project.md", "runs.md", "log.md", "work-log.md", "decision.md", "question.md",
                     "delivery.md", "topic.md"):
            self.assertIn(("pages", page), kinds)

    def test_only_curly_placeholders_and_flat_front_matter(self):
        for kind, name, text in self.templates():
            self.assertNotRegex(text, r"<[a-z][^>]*>", "%s/%s uses an angle placeholder" % (kind, name))
            self.assertNotRegex(text, r"\bTODO\b|\bTBD\b", "%s/%s" % (kind, name))
            filled = wiki_check.PLACEHOLDER_RE.sub("x", text)
            fm, problems, _body = wiki_check.parse_page(filled)
            if name != "log.md":
                self.assertIsNotNone(fm, "%s/%s has no front matter" % (kind, name))
                self.assertEqual(problems, [], "%s/%s" % (kind, name))

    def test_routine_templates_have_headings_and_matching_skill(self):
        for kind, name, text in self.templates():
            if kind != "routines":
                continue
            page = wiki_check.Page("routines/" + name, text)
            self.assertEqual(page.headings(), list(wiki_check.ROUTINE_HEADINGS), name)
            skill = re.match(r"^([a-z]+)", name).group(1)
            self.assertEqual(page.get("skill"), skill, name)
            self.assertEqual(wiki_check.content_lines(page.section("Loosened rules")), ["None."], name)


if __name__ == "__main__":
    unittest.main()
