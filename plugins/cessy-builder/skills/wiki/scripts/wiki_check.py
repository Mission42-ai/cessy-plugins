#!/usr/bin/env python3
"""Check the structure of a cessy-builder project wiki.

Standard library only, Python 3.9 or later. The contract is
shared/wiki-validator.md in the plugin root.

    python3 wiki_check.py check <project>/docs/wiki [--today YYYY-MM-DD]
    python3 wiki_check.py index <project>/docs/wiki [--write]

`index` prints the generated index.md; with --write it writes it.

Exit codes: 0 no errors (notices allowed), 1 errors, 2 usage error or an
unreadable wiki or plugin. One line per finding on standard output:
`LEVEL code path: message`. A green run checks structure, not truth.
"""

import argparse
import datetime
import json
import os
import re
import sys
from collections import namedtuple
from urllib.parse import unquote

PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
KIT_PATH = os.path.join(PLUGIN_ROOT, "shared", "kit.json")

ERROR = "ERROR"
NOTICE = "NOTICE"
Finding = namedtuple("Finding", "level code path message")

# Layout (shared/wiki-layout.md)
FOLDERS = ("meta", "routines", "decisions", "questions", "deliveries", "topics")
ROOT_FILES = ("index.md", "log.md", "work-log.md")
META_FILES = ("project.md", "runs.md")
REQUIRED_FILES = ("index.md", "log.md", "meta/project.md", "meta/runs.md")
GENERATED = ("index.md", "log.md")
FIXED_TYPES = {"meta/project.md": "Project", "meta/runs.md": "RunLog", "work-log.md": "WorkLog"}
FOLDER_TYPES = {
    "routines": "Routine",
    "decisions": "Decision",
    "questions": "Question",
    "deliveries": "Delivery",
    "topics": "Topic",
}
STATUSES = {
    "Project": ("active",),
    "RunLog": ("active",),
    "Routine": ("active",),
    "Decision": ("active", "superseded"),
    "Question": ("open", "closed"),
    "Delivery": ("in-progress", "released", "rolled-back", "abandoned"),
    "WorkLog": ("active",),
    "Topic": ("active", "superseded"),
}
COMMON_KEYS = ("type", "title", "description", "status", "updated")
REQUIRED_KEYS = {
    "Project": ("kit_version", "language", "timezone", "app_name", "app_id", "work_lives_in", "upstream_feedback"),
    "Routine": ("skill", "kit_version"),
    "Decision": ("decided_on", "decided_by"),
    "Question": ("raised_on",),
    "Delivery": ("work_item", "task_run"),
}
DATE_KEYS = ("updated", "review_by", "decided_on", "raised_on", "released_on")
PROJECT_SECTIONS = ("What this app is for", "Who works on it", "Where our work lives", "Extra risk items",
                    "Language and tone")

# Routines (shared/routines.md; format and declarations: shared/routine-changes.md)
ROUTINE_SKILLS = ("plan", "deliver", "review", "release", "steward", "dream")
ROUTINE_HEADINGS = ("When this applies", "Our steps", "Stricter rules", "Loosened rules", "History")

# Work items (shared/work-item.md; work log and board: shared/where-work-lives.md)
WORK_STATUSES = ("backlog", "ready", "in-progress", "in-review", "done", "cancelled")
BOARD_LABELS = ("Create item", "Move item", "Update item", "List", "Status values")
WORK_LOG_SECTIONS = ("In progress", "In review", "Ready", "Backlog", "Done and cancelled")
SECTION_STATUS = {"In progress": "in-progress", "In review": "in-review", "Ready": "ready", "Backlog": "backlog"}
ITEM_ID = r"[A-Z]{1,4}-[0-9]+"

# Deliveries (shared/delivery-summary.md)
DELIVERY_SECTIONS = ("What changed for the business", "Work item", "How it was checked",
                     "Decisions made during delivery", "Way back")
RELEASE_KEYS = ("changeset", "release", "previous_release", "released_on", "released_by")

# Run state (shared/run-state.md) and categories (shared/interventions-and-feedback.md)
RUN_KEYS_TIME = ("steward_started_at", "dream_sources_until")
RUN_KEYS_DATE = ("steward_last_run_date", "dream_last_run_date")
RUN_SECTIONS = ("Steward runs", "Dream runs", "Patterns seen once", "Upstream reports",
                "Corrections without a Task Run")
CATEGORIES = ("scenario-coverage", "scenario-drift", "evidence", "model-quality", "ui-quality", "data-safety",
              "access", "risk-class", "way-back", "scope", "language", "platform-friction", "other")
SKILLS = ("setup", "plan", "deliver", "review", "wiki", "steward", "dream")
REPORT_KINDS = ("platform friction", "plugin observation")

STALE_DELIVERY_DAYS = 14
STALE_QUESTION_DAYS = 30
PAGE_WORD_LIMIT = 1500
SIZE_EXEMPT = ("index.md", "log.md", "meta/runs.md")
# Whatever lies in docs/wiki is saved with the notes; files that are not pages are still scanned for secrets.
RAW_SCAN_SKIP = (".git",)

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
KEY_LINE_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):(?:[ \t]+(.*?))?[ \t]*$")
TIMEZONE_RE = re.compile(r"^(?:UTC|[A-Za-z][A-Za-z0-9_+-]*(?:/[A-Za-z0-9_+-]+)+)$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
H2_RE = re.compile(r"^##(?!#)\s+(.+?)\s*$")
LINK_RE = re.compile(r"!?\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
PLACEHOLDER_RE = re.compile(r"\{\{.*?\}\}")
BULLET_RE = re.compile(r"^[-*+]\s+")
RULE_LEAD_RE = re.compile(r"^\[([A-Z]+-[A-Za-z0-9-]+)\]")
ANY_RULE_ID_RE = re.compile(r"\[([A-Z]{2,}-[A-Za-z0-9-]+)\]")
BRACKET_ID_RE = re.compile(r"\[((?:BD|SR|PX)-[A-Za-z0-9-]+)\]")
# Rule IDs written without brackets, e.g. in a declaration's scope text.
BARE_RULE_ID_RE = re.compile(r"(?<![A-Za-z0-9-])((?:BD|SR)-[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)*|PX-[a-z0-9]+(?:-[a-z0-9]+)*)"
                             r"(?![A-Za-z0-9])")
H1_RE = re.compile(r"^#(?!#)\s+\S")
PX_RE = re.compile(r"^PX-[a-z0-9]+(?:-[a-z0-9]+)*$")
ITEM_ID_RE = re.compile(r"^%s$" % ITEM_ID)
ITEM_HEAD_RE = re.compile(r"^###\s+(%s)\s+\S" % ITEM_ID)
DONE_LINE_RE = re.compile(r"^- (%s) (.+?) \| (done|cancelled) (\S+)(?: \| (.+))?$" % ITEM_ID)
SUB_ITEMS_RE = re.compile(r"^sub-items %s(?:, %s)*$" % (ITEM_ID, ITEM_ID))
DISPOSITIONS = (", already covered", ", proposed to the builder", ", reported upstream only")
PATTERN_FIELD_RE = re.compile(r"^\S.*? \([0-9]+\)(%s)?$" % "|".join(re.escape(d) for d in DISPOSITIONS))
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
OBSERVED_RE = re.compile(r"\(observed:([^()]*)\)")
DECIDED_RE = re.compile(r"\(decided:([^()]*)\)")
CORRECTION_RE = re.compile(r"\(correction:([^()]*)\)")
LOG_ENTRY_RE = re.compile(r"^- (\S+) (.+)$")
TRAILING_LINK_RE = re.compile(r"\[[^\]]+\]\([^)\s]+\)\s*$")
SENTENCE_END_RE = re.compile(r"[.!?](?=\s|$)")
SECRET_PATTERNS = (
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("cloud access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("API key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("access token", re.compile(r"\b(?:ghp|gho|ghs|ghu|github_pat)_[A-Za-z0-9_]{20,}")),
    ("chat token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("bearer token", re.compile(r"\bBearer\s+[A-Za-z0-9._~+/-]{20,}")),
    ("signed token", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.")),
    ("Cessy token", re.compile(r"\bces[a-z]*(?:-[a-z]+)+_[A-Za-z0-9._-]{16,}")),
    ("password or key value", re.compile(
        r"(?i)\b(?:password|passwort|kennwort|secret|api[_ -]?key|access[_ -]?token|client[_ -]?secret)"
        r"\s*[:=]\s*\S{6,}")),
)


# --------------------------------------------------------------------------
# Parsing helpers


def valid_date(value):
    if not DATE_RE.match(value or ""):
        return False
    try:
        datetime.datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        return False
    return True


def to_date(value):
    return datetime.datetime.strptime(value, "%Y-%m-%d").date() if valid_date(value) else None


def valid_time(value):
    if not TIME_RE.match(value or ""):
        return False
    try:
        datetime.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return False
    return True


def positive_int(value):
    return bool(re.match(r"^[1-9][0-9]*$", value or ""))


def _unquote(value):
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_flat(lines):
    """Parse flat `key: value` front matter. Returns (mapping, problems)."""
    data = {}
    problems = []
    for line in lines:
        if not line.strip():
            continue
        if line[0] in " \t" or line.lstrip().startswith("- "):
            problems.append("nested values and lists are not allowed: %r" % line.strip())
            continue
        match = KEY_LINE_RE.match(line)
        if not match:
            problems.append("not a flat 'key: value' line: %r" % line.strip())
            continue
        key, value = match.group(1), (match.group(2) or "").strip()
        if value[:1] in ("[", "{", "|", ">", "&", "*", "!"):
            problems.append("key %r: lists, maps and block values are not allowed" % key)
        if key in data:
            problems.append("duplicate key %r" % key)
            continue
        data[key] = _unquote(value)
    return data, problems


def parse_page(text):
    """Return (front matter or None, problems, body)."""
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None, [], text
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            data, problems = parse_flat(lines[1:index])
            return data, problems, "\n".join(lines[index + 1:])
    return None, ["front matter is not closed with '---'"], text


def code_free(text):
    """Lines of text with fenced code blanked and inline code removed."""
    kept = []
    in_fence = False
    for line in text.split("\n"):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            kept.append("")
            continue
        kept.append("" if in_fence else INLINE_CODE_RE.sub("", line))
    return kept


def split_sections(body):
    """Return (preamble lines, [(heading, lines)]) for `##` headings outside code."""
    preamble = []
    sections = []
    current = None
    in_fence = False
    for line in body.split("\n"):
        if FENCE_RE.match(line):
            in_fence = not in_fence
        match = None if in_fence else H2_RE.match(line)
        if match:
            current = (match.group(1), [])
            sections.append(current)
        elif current is None:
            preamble.append(line)
        else:
            current[1].append(line)
    return preamble, sections


def content_lines(lines):
    return [line for line in lines if line.strip() and not FENCE_RE.match(line)]


def bullets(lines):
    """Return (bullet texts with continuation lines joined, stray non-bullet lines)."""
    items = []
    stray = []
    for line in lines:
        if not line.strip() or FENCE_RE.match(line):
            continue
        if BULLET_RE.match(line):
            items.append(BULLET_RE.sub("", line).strip())
        elif line[0] in " \t" and items:
            items[-1] += " " + line.strip()
        else:
            stray.append(line.strip())
    return items, stray


def link_target(value):
    match = LINK_RE.search(value or "")
    return match.group(2) if match else (value or "").strip()


def is_external(target):
    return bool(SCHEME_RE.match(target)) or target.startswith("#")


class Page(object):
    def __init__(self, rel, text):
        self.rel = rel
        self.text = text
        self.fm, self.fm_problems, self.body = parse_page(text)
        self.preamble, self.sections = split_sections(self.body)

    def get(self, key):
        return (self.fm or {}).get(key, "")

    def section(self, heading):
        for title, lines in self.sections:
            if title == heading:
                return lines
        return None

    def headings(self):
        return [title for title, _lines in self.sections]


# --------------------------------------------------------------------------
# Loading


def load_kit(path=KIT_PATH):
    with open(path, "r", encoding="utf-8") as handle:
        kit = json.load(handle)
    for key in ("kit_version", "min_supported_kit_version", "rules", "routine_topic_skills", "loosening_phrases"):
        if key not in kit:
            raise ValueError("kit.json lacks %r" % key)
    return kit


def expected_type(rel):
    if rel in FIXED_TYPES:
        return FIXED_TYPES[rel]
    return FOLDER_TYPES.get(rel.split("/", 1)[0]) if "/" in rel else None


HIDDEN_REASON = ("hidden %s in the wiki; it would be saved with the notes. Only Markdown pages belong here; "
                 "remove it or keep it outside docs/wiki")


def other_files(wiki, pages):
    """Every file under the wiki that is not a loaded page, as relative paths (for the secret scan)."""
    found = []
    for dirpath, dirnames, filenames in os.walk(wiki):
        dirnames[:] = sorted(name for name in dirnames if name not in RAW_SCAN_SKIP)
        for name in sorted(filenames):
            rel = os.path.relpath(os.path.join(dirpath, name), wiki).replace(os.sep, "/")
            if rel not in pages:
                found.append(rel)
    return found


def collect(wiki, findings=None):
    """Read every page the layout allows. Returns {relative path: Page}."""
    findings = [] if findings is None else findings
    pages = {}
    for dirpath, dirnames, filenames in os.walk(wiki):
        dirnames[:] = sorted(dirnames)
        rel_dir = os.path.relpath(dirpath, wiki).replace(os.sep, "/")
        top = rel_dir == "."
        for name in list(dirnames):
            if name.startswith(".") or not top or name not in FOLDERS:
                where = name if top else rel_dir + "/" + name
                if name.startswith("."):
                    reason = HIDDEN_REASON % "folder"
                else:
                    reason = "folder not allowed in the wiki" if top else "subfolders are not allowed"
                findings.append(Finding(ERROR, "structure", where + "/", reason))
                dirnames.remove(name)
        for name in sorted(filenames):
            rel = name if top else rel_dir + "/" + name
            if name.startswith("."):
                findings.append(Finding(ERROR, "structure", rel, HIDDEN_REASON % "file"))
                continue
            if not name.endswith(".md"):
                findings.append(Finding(ERROR, "structure", rel,
                                        "only Markdown pages belong in the wiki; keep other files outside it, "
                                        "for example in docs/files/"))
                continue
            if (top and name not in ROOT_FILES) or (rel_dir == "meta" and name not in META_FILES):
                findings.append(Finding(ERROR, "structure", rel, "page not allowed here; see the wiki layout"))
                continue
            try:
                with open(os.path.join(dirpath, name), "r", encoding="utf-8") as handle:
                    text = handle.read()
            except (OSError, UnicodeDecodeError):
                findings.append(Finding(ERROR, "structure", rel, "not readable as UTF-8 text"))
                continue
            pages[rel] = Page(rel, text.lstrip("﻿").replace("\r\n", "\n"))
    return pages


# --------------------------------------------------------------------------
# Index


INDEX_GROUPS = (
    ("Project", "meta/"),
    ("Work log", "work-log.md"),
    ("Routines", "routines/"),
    ("Decisions", "decisions/"),
    ("Questions", "questions/"),
    ("Deliveries", "deliveries/"),
    ("Topics", "topics/"),
)


def _escape_title(title):
    return title.replace("[", "\\[").replace("]", "\\]")


def build_index(pages):
    lines = ["# Index", "", "Generated from each page's title and description. Do not edit by hand."]
    for heading, prefix in INDEX_GROUPS:
        members = sorted(rel for rel in pages if rel == prefix or (prefix.endswith("/") and rel.startswith(prefix)))
        if heading == "Deliveries":
            members.reverse()
        if not members:
            continue
        lines += ["", "## " + heading, ""]
        for rel in members:
            page = pages[rel]
            title = page.get("title") or os.path.splitext(os.path.basename(rel))[0]
            entry = "- [%s](%s)" % (_escape_title(title), rel)
            status = page.get("status")
            if status and status != "active":
                entry += " (%s)" % status
            if page.get("description"):
                entry += ": " + page.get("description")
            lines.append(entry)
    return "\n".join(lines) + "\n"


def index_pages(pages):
    return {rel: page for rel, page in pages.items() if rel not in GENERATED}


# --------------------------------------------------------------------------
# Checks


class Checker(object):
    def __init__(self, wiki, kit, today):
        self.wiki = os.path.abspath(wiki)
        self.kit = kit
        self.today = today
        self.rules = dict((rule["id"], rule["loosenable"]) for rule in kit["rules"])
        self.topic_skills = tuple(kit["routine_topic_skills"])
        self.findings = []
        self.pages = {}
        self.typed = {}
        self.declared = set()  # decision pages linked from a valid loosening declaration

    def error(self, code, path, message):
        self.findings.append(Finding(ERROR, code, path, message))

    def notice(self, code, path, message):
        self.findings.append(Finding(NOTICE, code, path, message))

    def run(self):
        self.pages = collect(self.wiki, self.findings)
        self.check_structure()
        self.check_front_matter()
        self.check_index()
        self.check_links()
        self.check_kit_version()
        self.check_routines()
        self.check_loosening_elsewhere()
        self.check_project_root()
        self.check_project()
        self.check_work_log()
        self.check_decisions()
        self.check_deliveries()
        self.check_run_state()
        self.check_evidence()
        self.check_log()
        self.check_stale()
        self.check_secrets()
        return self.findings

    # helpers

    def resolve(self, page_rel, target):
        path = unquote(target.split("#", 1)[0].split("?", 1)[0])
        if not path:
            return None
        return os.path.normpath(os.path.join(self.wiki, os.path.dirname(page_rel), path))

    def rel_of(self, absolute):
        return os.path.relpath(absolute, self.wiki).replace(os.sep, "/")

    def typed_in(self, folder):
        return sorted((rel, page) for rel, page in self.typed.items() if rel.startswith(folder + "/"))

    # 1. Structure

    def check_structure(self):
        for rel in REQUIRED_FILES:
            if rel not in self.pages:
                self.error("structure", rel, "missing")
        for rel, page in sorted(self.pages.items()):
            if rel in GENERATED:
                continue
            wanted = expected_type(rel)
            if page.fm is None:
                problem = page.fm_problems[0] if page.fm_problems else "missing; the page must start with '---'"
                self.error("front-matter", rel, problem)
                continue
            actual = page.fm.get("type", "")
            if actual != wanted:
                self.error("structure", rel, "type must be %s for this place, found %r" % (wanted, actual))
                continue
            self.typed[rel] = page

    # 2. Front matter

    def check_front_matter(self):
        for rel, page in sorted(self.pages.items()):
            match = PLACEHOLDER_RE.search(page.text)
            if match:
                count = len(PLACEHOLDER_RE.findall(page.text))
                self.error("placeholder", rel, "%d unfilled placeholder(s), first %s; fill or remove them"
                           % (count, match.group(0)))
            if page.fm is not None and rel not in GENERATED:
                for problem in page.fm_problems:
                    self.error("front-matter", rel, problem)
        for rel, page in sorted(self.typed.items()):
            kind = page.get("type")
            fm = page.fm
            for key in COMMON_KEYS + REQUIRED_KEYS.get(kind, ()):
                if not fm.get(key):
                    self.error("front-matter", rel, "required key %r is missing or empty" % key)
            status = fm.get("status")
            if status and status not in STATUSES[kind]:
                self.error("front-matter", rel, "status %r is not one of %s" % (status, ", ".join(STATUSES[kind])))
            for key in DATE_KEYS:
                if fm.get(key) and not valid_date(fm[key]):
                    self.error("front-matter", rel, "%s must be a date YYYY-MM-DD" % key)
            if kind in ("Project", "Routine") and fm.get("kit_version") and not positive_int(fm["kit_version"]):
                self.error("front-matter", rel, "kit_version must be a positive whole number")
            if kind == "Project":
                self._check_project_keys(rel, fm)
            elif kind == "Routine" and fm.get("skill") and fm["skill"] not in ROUTINE_SKILLS:
                self.error("front-matter", rel, "skill must be one of %s" % ", ".join(ROUTINE_SKILLS))
            elif kind == "Question" and status == "closed":
                target = link_target(fm.get("answered_by"))
                if not target:
                    self.error("front-matter", rel, "a closed question needs answered_by")
                elif not is_external(target):
                    resolved = self.resolve(rel, target)
                    if not resolved or not os.path.isfile(resolved):
                        self.error("link", rel, "answered_by %r does not resolve" % target)

    def _check_project_keys(self, rel, fm):
        enums = (("work_lives_in", ("cessy-board", "wiki-work-log")), ("upstream_feedback", ("allowed", "off")))
        for key, allowed in enums:
            if fm.get(key) and fm[key] not in allowed:
                self.error("front-matter", rel, "%s must be one of %s" % (key, ", ".join(allowed)))
        if fm.get("timezone") and not TIMEZONE_RE.match(fm["timezone"]):
            self.error("front-matter", rel, "timezone must be an IANA name such as Europe/Berlin")

    # 3. Index

    def check_index(self):
        page = self.pages.get("index.md")
        if page is None:
            return
        expected = build_index(index_pages(self.pages))
        normalise = lambda text: "\n".join(line.rstrip() for line in text.strip().split("\n"))
        if normalise(page.text) != normalise(expected):
            self.error("index", "index.md", "out of date; regenerate it with 'index --write'")

    # 4. Links

    def check_links(self):
        for rel, page in sorted(self.pages.items()):
            for number, line in enumerate(code_free(page.text), 1):
                for match in LINK_RE.finditer(line):
                    target = match.group(2)
                    if is_external(target):
                        continue
                    if target.startswith("/") or re.match(r"^[A-Za-z]:[\\/]", target):
                        self.error("link", rel, "line %d: absolute link %r; use a relative link" % (number, target))
                        continue
                    resolved = self.resolve(rel, target)
                    if resolved and not os.path.exists(resolved):
                        self.error("link", rel, "line %d: link %r does not resolve" % (number, target))

    # 5. Kit version

    def check_kit_version(self):
        project = self.typed.get("meta/project.md")
        if project is None or not positive_int(project.get("kit_version")):
            return
        current = int(self.kit["kit_version"])
        minimum = int(self.kit["min_supported_kit_version"])
        version = int(project.get("kit_version"))
        if version > current:
            self.error("kit-version", project.rel, "kit version %d is newer than this plugin (%d); update the plugin"
                       % (version, current))
        elif version < minimum:
            self.notice("kit-version", project.rel, "kit version %d is below the oldest supported (%d); only read "
                        "until the builder approves the migration" % (version, minimum))
        elif version < current:
            self.notice("kit-version", project.rel, "kit version %d is older than the plugin's (%d); propose the "
                        "migration" % (version, current))
        for rel, page in self.typed_in("routines"):
            if not positive_int(page.get("kit_version")):
                continue
            own = int(page.get("kit_version"))
            if own > current:
                self.error("kit-version", rel, "written for kit version %d, newer than this plugin (%d); update the "
                           "plugin" % (own, current))
            elif own < version:
                self.notice("kit-version", rel, "written for kit version %d; the project is at %d" % (own, version))

    # 6. and 7. Routines and loosening

    def routine_skill(self, name):
        match = re.match(r"^(%s)\.md$" % "|".join(ROUTINE_SKILLS), name)
        if match:
            return match.group(1)
        match = re.match(r"^(%s)-%s\.md$" % ("|".join(self.topic_skills), SLUG), name)
        return match.group(1) if match else None

    def check_routines(self):
        for rel, page in self.typed_in("routines"):
            name = rel.split("/", 1)[1]
            skill = self.routine_skill(name)
            if skill is None:
                self.error("routine", rel, "file name not allowed; use <skill>.md, or <skill>-<topic>.md for %s"
                           % ", ".join(self.topic_skills))
            elif page.get("skill") and page.get("skill") != skill:
                self.error("routine", rel, "skill %r does not match the file name (%s)" % (page.get("skill"), skill))
            if page.headings() != list(ROUTINE_HEADINGS):
                self.error("routine", rel, "needs exactly these ## headings in this order: %s"
                           % "; ".join(ROUTINE_HEADINGS))
            for heading, lines in page.sections:
                if heading in ROUTINE_HEADINGS and not content_lines(lines):
                    self.error("routine", rel, "section '%s' is empty; write 'None.'" % heading)
            self._check_preamble(page)
            self._check_history(page)
            self._check_rule_ids(page)
            self._check_loosened(page)
            self._check_phrases(page)

    def _check_history(self, page):
        lines = page.section("History")
        if lines is None:
            return
        items, stray = bullets(lines)
        if stray and stray != ["None."] or (stray and items):
            self.error("routine", page.rel, "History holds one bullet per change: '- YYYY-MM-DD who: what'")
        previous = None
        for item in items:
            match = re.match(r"^(\S+) [^:]*\S: \S", item)
            if not match or not valid_date(match.group(1)):
                self.error("routine", page.rel, "History line must read '- YYYY-MM-DD <who>: <what changed>': %r"
                           % item[:60])
                continue
            if previous is not None and match.group(1) > previous:
                self.error("routine", page.rel, "History lines must be newest first")
            previous = match.group(1)

    def _check_preamble(self, page):
        """Above the first heading a routine holds only its title (routine-changes.md, required format)."""
        lines = [line for line in page.preamble if line.strip()]
        if len(lines) > 1 or (lines and not H1_RE.match(lines[0])):
            self.error("routine", page.rel, "only the title line ('# ...') may stand above '## When this applies'; "
                       "move the rest into a section")

    def _check_rule_ids(self, page):
        for heading, lines in [(None, page.preamble)] + page.sections:
            # Raw text on purpose: an ID hidden in code still reads as a rule to an agent.
            found = BRACKET_ID_RE.findall("\n".join(lines))
            if heading in (None, "When this applies", "Our steps", "History") and found:
                self.error("loosening", page.rel, "rule IDs in brackets (%s) are only allowed under Stricter rules "
                           "and Loosened rules" % ", ".join(sorted(set(found))))
            elif heading == "Stricter rules":
                for rule_id in found:
                    if rule_id.startswith("PX-"):
                        if not PX_RE.match(rule_id):
                            self.error("loosening", page.rel, "project item %s must look like PX-<slug>" % rule_id)
                    elif rule_id not in self.rules:
                        self.error("loosening", page.rel, "unknown rule ID %s" % rule_id)

    def _check_loosened(self, page):
        lines = page.section("Loosened rules")
        if lines is None:
            return
        if any(FENCE_RE.match(line) for line in lines):
            self.error("loosening", page.rel, "Loosened rules holds no code blocks; only declaration bullets, "
                       "or 'None.'")
        items, stray = bullets(lines)
        if (items and stray) or (not items and stray and stray != ["None."]):
            self.error("loosening", page.rel, "Loosened rules holds only declaration bullets, or 'None.'")
        for item in items:
            self._check_declaration(page, item)

    def _check_declaration(self, page, item):
        match = RULE_LEAD_RE.match(item)
        if not match:
            self.error("loosening", page.rel, "a loosening must start with the rule ID in brackets: %r" % item[:60])
            return
        rule_id = match.group(1)
        # Bracketed or bare: a scope text that names another rule claims to waive it too.
        found = [(m.start(), m.group(1)) for m in ANY_RULE_ID_RE.finditer(item)]
        found += [(m.start(), m.group(1)) for m in BARE_RULE_ID_RE.finditer(item)]
        others = []
        for _position, other in sorted(found):
            if other != rule_id and other not in others:
                others.append(other)
        for other in [rule_id] + others:
            if other in self.rules and self.rules[other] != "with-decision":
                self.error("loosening", page.rel, "%s can never be loosened" % other)
        if others:
            self.error("loosening", page.rel, "one rule ID per declaration; %s also names %s"
                       % (rule_id, ", ".join(others)))
            return
        loosenable = self.rules.get(rule_id)
        if loosenable is None:
            self.error("loosening", page.rel, "unknown rule ID %s" % rule_id)
            return
        if loosenable != "with-decision":
            return  # reported above
        decisions_dir = os.path.join(self.wiki, "decisions")
        targets = [self.resolve(page.rel, target) for _text, target in LINK_RE.findall(item)
                   if not is_external(target)]
        targets = [target for target in targets if target and os.path.dirname(target) == decisions_dir]
        if not targets:
            self.error("loosening", page.rel, "%s must link its decision page in decisions/" % rule_id)
            return
        decision = self.pages.get(self.rel_of(targets[0]))
        if decision is None:
            self.error("loosening", page.rel, "%s links a decision page that does not exist" % rule_id)
            return
        problems = []
        if decision.get("type") != "Decision":
            problems.append("type Decision")
        if decision.get("status") != "active":
            problems.append("status active")
        if not valid_date(decision.get("decided_on")):
            problems.append("decided_on")
        if not decision.get("decided_by"):
            problems.append("decided_by")
        if decision.get("loosens") != rule_id:
            problems.append("loosens: %s" % rule_id)
        if problems:
            self.error("loosening", page.rel, "%s: the decision page %s lacks %s"
                       % (rule_id, decision.rel, ", ".join(problems)))
        else:
            self.declared.add(decision.rel)

    def _check_phrases(self, page):
        parts = list(page.preamble)
        for heading, lines in page.sections:
            if heading != "Loosened rules":
                parts.append(heading)
                parts.extend(lines)
        self._phrase_notice(page.rel, "\n".join(parts), "outside Loosened rules; declare it there with a "
                            "decision page, or reword")

    def _phrase_notice(self, rel, text, advice):
        text = text.lower()
        for phrase in self.kit["loosening_phrases"]:
            if phrase.lower() in text:
                self.notice("loosening", rel, "%r reads like a loosening %s" % (phrase, advice))

    def check_loosening_elsewhere(self):
        """Pages that skills read but that can never loosen a rule (shared/routines.md, reading rule 5)."""
        advice = "but only a declaration in a routine loosens; reword it, or declare it with a decision page"
        for rel, page in sorted(self.typed.items()):
            if rel == "meta/project.md" or rel.startswith("topics/") or \
                    (rel.startswith("decisions/") and rel not in self.declared):
                self._phrase_notice(rel, page.body, advice)

    def check_project_root(self):
        """AGENTS.md and CLAUDE.md stay thin pointers (shared/wiki-layout.md)."""
        if os.path.basename(os.path.dirname(self.wiki)) != "docs":
            return
        root = os.path.dirname(os.path.dirname(self.wiki))
        texts = {}
        for name in ("AGENTS.md", "CLAUDE.md"):
            try:
                with open(os.path.join(root, name), "r", encoding="utf-8") as handle:
                    texts[name] = handle.read().lstrip("\ufeff").replace("\r\n", "\n")
            except (OSError, UnicodeDecodeError):
                continue
        rel = "../../%s"
        for name, text in sorted(texts.items()):
            self._scan_secrets(rel % name, text)
        agents = texts.get("AGENTS.md")
        if agents is not None:
            if re.search(r"^##", agents, re.M) or len(agents.split()) > 120 \
                    or "docs/wiki/meta/project.md" not in agents:
                self.notice("project", rel % "AGENTS.md", "holds more than the thin pointer of the setup "
                            "template; workflow rules belong in routines and never loosen anything here")
            self._phrase_notice(rel % "AGENTS.md", agents, "but only a declaration in a routine loosens")
        claude = texts.get("CLAUDE.md")
        if claude is not None:
            if claude.strip() != "@AGENTS.md":
                self.notice("project", rel % "CLAUDE.md", "should hold only '@AGENTS.md'")
            self._phrase_notice(rel % "CLAUDE.md", claude, "but only a declaration in a routine loosens")

    # 8. Project

    def check_project(self):
        page = self.typed.get("meta/project.md")
        if page is None:
            return
        for heading in PROJECT_SECTIONS:
            lines = page.section(heading)
            if lines is None:
                self.error("project", page.rel, "section '## %s' is missing" % heading)
            elif not content_lines(lines):
                self.error("project", page.rel, "section '## %s' is empty; write 'None.'" % heading)
        mode = page.get("work_lives_in")
        where = page.section("Where our work lives")
        if mode == "cessy-board" and where is not None:
            self._check_board_lines(page.rel, content_lines(where))
        has_log = "work-log.md" in self.pages
        if mode == "cessy-board" and has_log:
            self.error("project", "work-log.md", "work lives on the board; the work log must not exist")
        if mode == "wiki-work-log" and not has_log:
            self.error("project", "work-log.md", "missing; work_lives_in is wiki-work-log")
        risks = page.section("Extra risk items")
        if risks is not None:
            items, stray = bullets(risks)
            if stray and (items or stray != ["None."]):
                self.error("project", page.rel, "Extra risk items holds only '- [PX-<slug>] ...' bullets, or 'None.'")
            seen = set()
            for item in items:
                match = re.match(r"^\[(PX-[^\]]*)\]\s+\S", item)
                if not match or not PX_RE.match(match.group(1)):
                    self.error("project", page.rel, "extra risk item must start with [PX-<slug>]: %r" % item[:60])
                elif match.group(1) in seen:
                    self.error("project", page.rel, "extra risk item %s is listed twice" % match.group(1))
                else:
                    seen.add(match.group(1))

    def _check_board_lines(self, rel, lines):
        found = {}
        for line in lines:
            label, sep, value = line.partition(":")
            label = label.strip()
            if not sep or label not in BOARD_LABELS:
                self.error("project", rel, "Where our work lives holds only the board lines (%s); found %r"
                           % (", ".join(BOARD_LABELS), line.strip()[:60]))
            elif label in found:
                self.error("project", rel, "board line '%s' appears twice" % label)
            elif not value.strip():
                self.error("project", rel, "board line '%s' has no value" % label)
            else:
                found[label] = value.strip()
        for label in BOARD_LABELS:
            if label not in found and not any(line.partition(":")[0].strip() == label for line in lines):
                self.error("project", rel, "board line '%s: ...' is missing" % label)
        for pair in (found.get("Status values") or "").split(","):
            if not pair.strip():
                continue
            app_value, sep, status = pair.partition("=")
            if not sep or not app_value.strip() or status.strip() not in WORK_STATUSES:
                self.error("project", rel, "status value %r must be <app value>=<%s>"
                           % (pair.strip(), "|".join(WORK_STATUSES)))

    # Work log (shared/where-work-lives.md)

    def check_work_log(self):
        page = self.typed.get("work-log.md")
        if page is None:
            return
        if page.headings() != list(WORK_LOG_SECTIONS):
            self.error("work-log", page.rel, "needs exactly these ## headings in this order: %s"
                       % "; ".join(WORK_LOG_SECTIONS))
        seen = set()
        for heading, lines in page.sections:
            if heading in SECTION_STATUS:
                self._check_open_items(page.rel, heading, lines, seen)
            elif heading == "Done and cancelled":
                for line in content_lines(lines):
                    if line.strip() == "None.":
                        continue
                    match = DONE_LINE_RE.match(line.strip())
                    if not match:
                        self.error("work-log", page.rel, "finished item must be one line "
                                   "'- <ID> <title> | done YYYY-MM-DD | [delivery](...)': %r" % line.strip()[:60])
                        continue
                    item_id, _title, state, day, rest = match.groups()
                    if not valid_date(day):
                        self.error("work-log", page.rel, "%s: date must be YYYY-MM-DD" % item_id)
                    if state == "done" and not self._done_target(rest):
                        self.error("work-log", page.rel, "%s: a done item links its delivery record, the decision "
                                   "page of a spike, or lists a program's 'sub-items <IDs>'" % item_id)
                    self._seen(page.rel, item_id, seen)

    @staticmethod
    def _done_target(rest):
        rest = (rest or "").strip()
        if SUB_ITEMS_RE.match(rest):
            return True
        match = LINK_RE.fullmatch(rest)
        return bool(match) and re.match(r"^(?:deliveries|decisions)/", match.group(2)) is not None

    def _check_open_items(self, rel, heading, lines, seen):
        current = None
        status_found = {}
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("###"):
                match = ITEM_HEAD_RE.match(stripped)
                if not match:
                    self.error("work-log", rel, "item heading must be '### <ID> <title>': %r" % stripped[:60])
                    current = None
                    continue
                current = match.group(1)
                status_found[current] = None
                self._seen(rel, current, seen)
            elif current is None:
                if stripped and stripped != "None." and not FENCE_RE.match(line):
                    self.error("work-log", rel, "under '%s' write each item as a '### <ID> <title>' block" % heading)
            elif stripped.startswith("Status:") and status_found[current] is None:
                status_found[current] = stripped.split(":", 1)[1].strip()
        for item_id, status in status_found.items():
            if status != SECTION_STATUS[heading]:
                self.error("work-log", rel, "%s sits under '%s' but its Status line says %r"
                           % (item_id, heading, status))

    def _seen(self, rel, item_id, seen):
        if item_id in seen:
            self.error("work-log", rel, "item %s appears twice" % item_id)
        seen.add(item_id)

    # 9. Decisions

    def check_decisions(self):
        for rel, page in self.typed_in("decisions"):
            name = rel.split("/", 1)[1]
            if not valid_date(name[:10]) or not re.match(r"^\d{4}-\d{2}-\d{2}-%s\.md$" % SLUG, name):
                self.error("decision", rel, "file name must be YYYY-MM-DD-<slug>.md")
            status = page.get("status")
            successor = link_target(page.get("superseded_by"))
            if status == "superseded":
                if not successor:
                    self.error("decision", rel, "a superseded decision needs superseded_by")
                else:
                    resolved = self.resolve(rel, successor)
                    target = self.pages.get(self.rel_of(resolved)) if resolved else None
                    if target is None or target.get("type") != "Decision" or target.rel == rel:
                        self.error("decision", rel, "superseded_by %r must point to another existing decision"
                                   % successor)
            elif successor:
                self.error("decision", rel, "superseded_by is set but status is %r" % status)
            loosens = page.get("loosens")
            if loosens and self.rules.get(loosens) != "with-decision":
                self.error("decision", rel, "loosens %r is not a rule that can be loosened" % loosens)

    # 10. Deliveries

    def check_deliveries(self):
        runs = {}
        for rel, page in self.typed_in("deliveries"):
            fm = page.fm
            item = fm.get("work_item", "")
            if item and not ITEM_ID_RE.match(item):
                self.error("delivery", rel, "work_item %r is not an item ID such as W-7" % item)
            name = rel.split("/", 1)[1]
            if item and name != "%s-%s.md" % (name[:10], item.lower()) or not valid_date(name[:10]):
                self.error("delivery", rel, "file name must be YYYY-MM-DD-<work item in lower case>.md")
            for key, allowed in (("risk_class", ("normal", "builder-decides")),
                                 ("review", ("approved", "builder-accepted")),
                                 ("released_by", ("agent", "builder"))):
                if fm.get(key) and fm[key] not in allowed:
                    self.error("delivery", rel, "%s must be one of %s" % (key, ", ".join(allowed)))
            status = fm.get("status")
            if status in ("released", "rolled-back"):
                needed = RELEASE_KEYS + (("rollback_release",) if status == "rolled-back" else ())
                missing = [key for key in needed if not fm.get(key)]
                if missing:
                    self.error("delivery", rel, "status %s needs %s" % (status, ", ".join(missing)))
                way_back = page.section("Way back")
                if way_back is None or not [l for l in content_lines(way_back) if l.strip() != "None."]:
                    self.error("delivery", rel, "status %s needs a filled '## Way back'" % status)
            if status in ("released", "rolled-back") and not fm.get("review"):
                decided = page.section("Decisions made during delivery") or []
                if not self._links_declared_review(rel, decided):
                    self.error("delivery", rel, "released without a review verdict; link the SR-REVIEW decision "
                               "page under 'Decisions made during delivery'")
            for heading in DELIVERY_SECTIONS:
                if page.section(heading) is None:
                    self.error("delivery", rel, "section '## %s' is missing" % heading)
            task_run = fm.get("task_run")
            if task_run:
                if task_run in runs:
                    self.error("delivery", rel, "the same task_run is already recorded in %s" % runs[task_run])
                else:
                    runs[task_run] = rel

    def _links_declared_review(self, rel, lines):
        for _text, target in LINK_RE.findall("\n".join(lines)):
            resolved = None if is_external(target) else self.resolve(rel, target)
            decision = self.pages.get(self.rel_of(resolved)) if resolved else None
            if decision is not None and decision.get("loosens") == "SR-REVIEW" \
                    and decision.rel in self.declared:
                return True
        return False

    # 11. Run state

    def check_run_state(self):
        page = self.typed.get("meta/runs.md")
        if page is None:
            return
        for key in RUN_KEYS_TIME + RUN_KEYS_DATE:
            if key not in page.fm:
                self.error("run-state", page.rel, "key %r is missing (leave it empty until the first run)" % key)
            elif page.fm[key]:
                ok = valid_time(page.fm[key]) if key in RUN_KEYS_TIME else valid_date(page.fm[key])
                if not ok:
                    shape = "UTC time YYYY-MM-DDTHH:MM:SSZ" if key in RUN_KEYS_TIME else "date YYYY-MM-DD"
                    self.error("run-state", page.rel, "%s must be a %s" % (key, shape))
        if page.headings() != list(RUN_SECTIONS):
            self.error("run-state", page.rel, "needs exactly these ## headings in this order: %s"
                       % "; ".join(RUN_SECTIONS))
        checks = {
            "Steward runs": (4, self._steward_line),
            "Dream runs": (6, self._dream_line),
            "Patterns seen once": (4, self._pattern_line),
            "Upstream reports": (6, self._upstream_line),
            "Corrections without a Task Run": (4, self._correction_line),
        }
        for heading, lines in page.sections:
            if heading not in checks:
                continue
            width, check = checks[heading]
            previous = None
            for line in content_lines(lines):
                line = line.strip()
                if line == "None.":
                    continue
                fields = line[2:].split(" | ", width - 1) if line.startswith("- ") else []
                fields = [field.strip() for field in fields]
                if len(fields) != width or not valid_date(fields[0]) or not all(fields):
                    self.error("run-state", page.rel, "%s: line must be '- YYYY-MM-DD | ...' with %d fields: %r"
                               % (heading, width, line[:60]))
                    continue
                problem = check(fields)
                if problem:
                    self.error("run-state", page.rel, "%s: %s: %r" % (heading, problem, line[:60]))
                if previous is not None and fields[0] > previous:
                    self.error("run-state", page.rel, "%s: lines must be newest first" % heading)
                previous = fields[0]

    @staticmethod
    def _steward_line(fields):
        if fields[1] != "completed" and not re.match(r"^could not finish: \S", fields[1]):
            return "second field is 'completed' or 'could not finish: <reason>'"
        if not fields[2].startswith("resumed: "):
            return "third field is 'resumed: <item IDs or ->'"
        return None

    @staticmethod
    def _dream_line(fields):
        state, pattern, changed = fields[1], fields[2], fields[3]
        if state not in ("change", "no-pattern") and not re.match(r"^failed: \S", state):
            return "second field is change, no-pattern or 'failed: <reason>'"
        match = PATTERN_FIELD_RE.match(pattern)
        if pattern != "-" and not match:
            return "third field is '-' or '<pattern> (<n>)'"
        disposition = match.group(1) if match else None
        if state == "no-pattern" and match and not disposition:
            return "third field of no-pattern ends with %s" % " or ".join(repr(d) for d in DISPOSITIONS)
        if state != "no-pattern" and disposition:
            return "only no-pattern names what happened instead (%r)" % disposition
        if state == "change" and (not match or not LINK_RE.search(changed)):
            return "a change names its pattern and links the changed page"
        if not fields[4].startswith("next check: "):
            return "fifth field is 'next check: <what>'"
        if not fields[5].startswith("unread: "):
            return "sixth field is 'unread: <sources or ->'"
        return None

    @staticmethod
    def _pattern_line(fields):
        return None if fields[1] in CATEGORIES else "unknown category %r" % fields[1]

    @staticmethod
    def _upstream_line(fields):
        if fields[1] not in REPORT_KINDS:
            return "kind is %s" % " or ".join(REPORT_KINDS)
        if fields[2] not in SKILLS:
            return "unknown skill %r" % fields[2]
        if not re.match(r"^count [0-9]+$", fields[4]):
            return "fifth field is 'count <n>'"
        if not re.match(r"^(?:sent \S+|not sent: \S.*)$", fields[5]):
            return "sixth field is 'sent <feedback id>' or 'not sent: <reason>'"
        return None

    @staticmethod
    def _correction_line(fields):
        if fields[1] not in CATEGORIES:
            return "unknown category %r" % fields[1]
        if fields[2] not in SKILLS:
            return "unknown skill %r" % fields[2]
        return None

    # 12. Evidence markers

    def check_evidence(self):
        for rel, page in sorted(self.pages.items()):
            for number, line in enumerate(code_free(page.text), 1):
                for inner in OBSERVED_RE.findall(line):
                    match = re.match(r"^\s*(\S.*?)\s*,\s*(\S+)\s*$", inner)
                    if not match or not valid_date(match.group(2)):
                        self.error("evidence", rel, "line %d: write (observed: <tool or screen>, YYYY-MM-DD)" % number)
                for inner in DECIDED_RE.findall(line):
                    match = re.match(r"^\s*(\S+)\s*,\s*(\S.*?)\s*$", inner)
                    if not match or not valid_date(match.group(1)):
                        self.error("evidence", rel, "line %d: write (decided: YYYY-MM-DD, <person or role>)" % number)
                for inner in CORRECTION_RE.findall(line):
                    match = re.match(r"^\s*(\S+)\s*,\s*(\S+)\s*,\s*(\S.*?)\s*$", inner)
                    if not match or match.group(1) not in CATEGORIES or not valid_date(match.group(2)):
                        self.error("evidence", rel, "line %d: write (correction: <category>, YYYY-MM-DD, <person>)"
                                   % number)

    # 13. Log

    def check_log(self):
        page = self.pages.get("log.md")
        if page is None:
            return
        previous = None
        for number, line in enumerate(page.text.split("\n"), 1):
            if not BULLET_RE.match(line):
                continue
            match = LOG_ENTRY_RE.match(line.strip())
            if not match or not valid_date(match.group(1)):
                self.notice("log", "log.md", "line %d: an entry starts with '- YYYY-MM-DD '" % number)
                continue
            text = match.group(2)
            link = TRAILING_LINK_RE.search(text)
            if not link:
                self.notice("log", "log.md", "line %d: an entry ends with a link to the changed page" % number)
            sentences = text[:link.start()] if link else text
            if len(SENTENCE_END_RE.findall(sentences.strip())) > 3:
                self.notice("log", "log.md", "line %d: an entry has at most three sentences" % number)
            if previous is not None and match.group(1) > previous:
                self.notice("log", "log.md", "line %d: entries are newest first" % number)
            previous = match.group(1)

    # 14. Stale

    def check_stale(self):
        for rel, page in sorted(self.typed.items()):
            review_by = to_date(page.get("review_by"))
            if review_by and review_by < self.today:
                self.notice("stale", rel, "review_by %s has passed; ask someone to re-check the page" % review_by)
            if page.get("type") == "Delivery" and page.get("status") == "in-progress":
                updated = to_date(page.get("updated"))
                if updated and (self.today - updated).days > STALE_DELIVERY_DAYS:
                    self.notice("stale", rel, "delivery in progress, not updated for over %d days"
                                % STALE_DELIVERY_DAYS)
            if page.get("type") == "Question" and page.get("status") == "open":
                raised = to_date(page.get("raised_on"))
                if raised and (self.today - raised).days > STALE_QUESTION_DAYS:
                    self.notice("stale", rel, "question open for over %d days" % STALE_QUESTION_DAYS)
        for rel, page in sorted(self.pages.items()):
            if rel in SIZE_EXEMPT:
                continue
            words = len(page.body.split())
            if words > PAGE_WORD_LIMIT:
                self.notice("stale", rel, "%d words, over the %d-word limit; split or shorten it"
                            % (words, PAGE_WORD_LIMIT))

    # 15. Secrets

    def check_secrets(self):
        for rel, page in sorted(self.pages.items()):
            self._scan_secrets(rel, page.text)
        # Files that are not pages (hidden, non-Markdown, in folders not allowed) are committed all the same.
        for rel in other_files(self.wiki, self.pages):
            try:
                with open(os.path.join(self.wiki, rel), "rb") as handle:  # line by line: any size, any bytes
                    self._scan_secrets(rel, (line.decode("utf-8", errors="replace") for line in handle))
            except OSError:
                continue

    def _scan_secrets(self, rel, lines):
        if isinstance(lines, str):
            lines = lines.split("\n")
        for number, line in enumerate(lines, 1):
            for kind, pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    self.error("secret", rel, "line %d looks like a %s; remove it before committing and tell "
                               "the builder" % (number, kind))


# --------------------------------------------------------------------------
# Command line


def project_today(wiki):
    """Today's date in the project's timezone, else the computer's."""
    try:
        with open(os.path.join(wiki, "meta", "project.md"), "r", encoding="utf-8") as handle:
            fm, _problems, _body = parse_page(handle.read())
        from zoneinfo import ZoneInfo  # Python 3.9+; needs time zone data
        return datetime.datetime.now(ZoneInfo((fm or {}).get("timezone", ""))).date()
    except Exception:  # any failure (no zone data, no project page) falls back to the local date
        return datetime.date.today()


def check_wiki(wiki, kit=None, today=None):
    kit = load_kit() if kit is None else kit
    today = project_today(wiki) if today is None else today
    findings = Checker(wiki, kit, today).run()
    order = {ERROR: 0, NOTICE: 1}
    return sorted(set(findings), key=lambda f: (f.path, order[f.level], f.code, f.message))


def format_finding(finding):
    return "%s %s %s: %s" % finding


def main(argv=None):
    # Finding lines and the index quote page titles; never crash on a non-UTF-8 console (Windows pipes).
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(prog="wiki_check.py", description="Check the structure of a project wiki.")
    commands = parser.add_subparsers(dest="command")
    check = commands.add_parser("check", help="check the wiki and print one line per finding")
    check.add_argument("wiki", help="the project's docs/wiki folder")
    check.add_argument("--today", help="date to judge staleness against, YYYY-MM-DD")
    index = commands.add_parser("index", help="print the generated index.md")
    index.add_argument("wiki", help="the project's docs/wiki folder")
    index.add_argument("--write", action="store_true", help="write index.md instead of printing it")
    args = parser.parse_args(argv)
    if not args.command:
        parser.print_usage(sys.stderr)
        return 2
    wiki = os.path.abspath(args.wiki)
    if not os.path.isdir(wiki):
        sys.stderr.write("wiki_check.py: %s is not a readable folder\n" % args.wiki)
        return 2
    try:
        kit = load_kit()
    except (OSError, ValueError) as exc:
        sys.stderr.write("wiki_check.py: cannot read the plugin's kit.json: %s\n" % exc)
        return 2

    if args.command == "index":
        content = build_index(index_pages(collect(wiki)))
        if not args.write:
            sys.stdout.write(content)
            return 0
        try:
            with open(os.path.join(wiki, "index.md"), "w", encoding="utf-8", newline="\n") as handle:
                handle.write(content)
        except OSError as exc:
            sys.stderr.write("wiki_check.py: cannot write index.md: %s\n" % exc)
            return 2
        return 0

    today = None
    if args.today:
        if not valid_date(args.today):
            sys.stderr.write("wiki_check.py: --today must be YYYY-MM-DD\n")
            return 2
        today = to_date(args.today)
    findings = check_wiki(wiki, kit, today)
    for finding in findings:
        print(format_finding(finding))
    errors = sum(1 for finding in findings if finding.level == ERROR)
    sys.stderr.write("%d error(s), %d notice(s)\n" % (errors, len(findings) - errors))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
