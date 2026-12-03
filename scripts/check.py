#!/usr/bin/env python3
"""Repository checks for the cessy-plugins marketplace.

Standard library only (Python 3.9+). Run from anywhere:

    python3 scripts/check.py [--root PATH] [--allow-missing] [--require-denylist]

Checks:
  * marketplace and plugin manifests parse and agree on name and version;
  * every SKILL.md: front matter (name matches folder, description present
    and within client limits, only portable keys) and its word budget;
  * the word budgets in docs/skill-briefs.md match the table below;
  * relative Markdown links resolve (inside plugins/ they must stay inside
    the plugin folder, because nothing else is installed); a link anchor
    and a quoted section name such as '"Rounds" in [x](x.md)' must name an
    existing heading of the target;
  * a fenced fixed prompt ('Use the cessy-builder ...') appears only in the
    shared contracts that own it, never as a copy;
  * a skill description over 500 characters is reported as a note;
  * no symlinks; the CHANGELOG has an entry for the plugin version;
  * shared/kit.json is valid and its `rules` equal the rule tables in
    shared/risk-and-release.md;
  * built-in confidentiality patterns (UUIDs, Task Run ids, tenant or app
    id parameters, home-folder paths) never appear in a tracked or new
    text file;
  * denylist scan: every term of the local denylist named by the
    environment variable CESSY_PLUGINS_DENYLIST (one term per line, '#'
    starts a comment) must not appear in any tracked or new text file. The
    denylist itself is never committed. Without --require-denylist a
    missing variable is only a note.

Exit code 0 when there are no errors (warnings and notes allowed), 1 on
errors, 2 on usage errors.
"""

import argparse
import json
import os
import re
import subprocess
import sys

MARKETPLACE_NAME = "cessy-plugins"
PLUGIN_NAME = "cessy-builder"
PLUGIN_DIR = os.path.join("plugins", PLUGIN_NAME)

# The single source of truth for skill word budgets (words in the SKILL.md
# body, front matter excluded). docs/skill-briefs.md must state the same.
SKILL_BUDGETS = {
    "setup": 700,
    "plan": 900,
    "deliver": 700,
    "review": 500,
    "wiki": 700,
    "steward": 500,
    "dream": 800,
}

# Front matter keys accepted by both Claude and the Codex skill validator.
ALLOWED_SKILL_KEYS = ("name", "description", "license", "metadata")
DESCRIPTION_MAX_CHARS = 1024  # Codex limit; Claude allows more
DESCRIPTION_AIM_CHARS = 500  # docs/skill-briefs.md: aim for 300 to 500
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
NAME_MAX_CHARS = 64
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")

# On-demand files must stay lean; above this a warning is printed.
LEAN_FILE_WORDS = 900

DENYLIST_ENV = "CESSY_PLUGINS_DENYLIST"

# Always-on patterns for material that must never be committed. Messages
# name only the kind, never the matched text.
BUILTIN_PATTERNS = (
    ("UUID", re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")),
    ("Task Run id", re.compile(r"\bwtr_[A-Za-z0-9]{6,}")),
    ("tenant or app id parameter", re.compile(r"\b(?:tenantId|appId)=[A-Za-z0-9_-]{4,}")),
    ("home-folder path", re.compile(r"/(?:Users|home)/[A-Za-z0-9._-]+")),
)

RULE_ID_RE = re.compile(r"^(?:BD|SR)-[A-Z]+$")
LOOSENABLE_VALUES = ("never", "with-decision")
ROUTINE_SKILLS = ("plan", "deliver", "review", "release", "steward", "dream")
RULE_ROW_RE = re.compile(r"^\|\s*((?:BD|SR)-[A-Z]+)\s*\|.*\|\s*([a-z][a-z -]*?)\s*\|\s*$")
SKIP_DIRS = {".git", ".tmp", "__pycache__", "node_modules"}

LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
PLUGIN_ROOT_REF_RE = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s`'\")\]]+)")
SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
BUDGET_DOC_RE = re.compile(r"\*\*Word budget:\*\*\s*(\d+)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
# '"<Heading>" in [x](path)', '"<Heading>" part of [x](path)', '[x](path) "<Heading>"'
QUOTED_BEFORE_RE = re.compile(
    r'"([A-Z][^"\n]{1,79})"\s+(?:(?:part|section|step|table)\s+)?(?:of|in)\s+\[[^\]]*\]\(\s*<?([^)\s>]+)>?\s*\)')
QUOTED_AFTER_RE = re.compile(r'\[[^\]]*\]\(\s*<?([^)\s>]+)>?\s*\)\s+"([A-Z][^"\n]{1,79})"')
PROMPT_LEAD = "Use the cessy-builder"
# The fixed prompts live once; skills link them (docs/skill-briefs.md).
PROMPT_OWNERS = (PLUGIN_DIR + "/shared/review-verdict.md", PLUGIN_DIR + "/shared/daily-run.md")


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []
        self.notes = []

    def error(self, where, message):
        self.errors.append("%s: %s" % (where, message))

    def warn(self, where, message):
        self.warnings.append("%s: %s" % (where, message))

    def note(self, where, message):
        self.notes.append("%s: %s" % (where, message))


def rel(root, path):
    return os.path.relpath(path, root).replace(os.sep, "/")


def read_text(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


def load_json(root, relpath, report, required=True):
    path = os.path.join(root, relpath)
    if not os.path.isfile(path):
        if required:
            report.error(relpath, "missing")
        return None
    try:
        return json.loads(read_text(path))
    except (ValueError, UnicodeDecodeError) as exc:
        report.error(relpath, "invalid JSON: %s" % exc)
        return None


# --------------------------------------------------------------------------
# Front matter


def split_front_matter(text):
    """Return (front_matter_lines, body) or (None, text) when absent."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return lines[1:index], "\n".join(lines[index + 1:])
    return None, text


def _unquote(value):
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        inner = value[1:-1]
        if value[0] == '"':
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
        else:
            inner = inner.replace("''", "'")
        return inner
    return value


def parse_front_matter(lines):
    """Parse the small YAML subset skills use.

    Returns (mapping, problems). Supports top-level `key: value`, quoted
    scalars, block scalars (`>` and `|`), plain multi-line continuation and
    nested blocks (kept as raw text). Anything else is a problem, never
    silently accepted.
    """
    data = {}
    problems = []
    key = None
    mode = None  # "block", "plain", "nested"
    buffer = []

    def finish():
        if key is None:
            return
        if mode == "block":
            data[key] = " ".join(part.strip() for part in buffer if part.strip())
        elif mode == "plain":
            data[key] = " ".join(part.strip() for part in buffer).strip()
        elif mode == "nested":
            data[key] = "\n".join(buffer)

    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            if mode == "block":
                buffer.append("")
            continue
        if line[0] in " \t":
            if key is None:
                problems.append("indented line without a key: %r" % line.strip())
            else:
                buffer.append(line)
            continue
        match = re.match(r"^([A-Za-z0-9_-]+):(?:\s+(.*))?$", line)
        if not match:
            problems.append("unsupported line: %r" % line)
            continue
        finish()
        key = match.group(1)
        raw = (match.group(2) or "").strip()
        if key in data:
            problems.append("duplicate key %r" % key)
        buffer = []
        if raw in (">", "|", ">-", "|-", ">+", "|+"):
            mode = "block"
        elif raw == "":
            mode = "nested"
        else:
            mode = "plain"
            buffer = [_unquote(raw)]
    finish()
    return data, problems


# --------------------------------------------------------------------------
# Manifests


def check_manifests(root, report):
    """Return the plugin version (or None)."""
    claude_market = load_json(root, ".claude-plugin/marketplace.json", report)
    codex_market = load_json(root, ".agents/plugins/marketplace.json", report, required=False)
    claude_plugin_rel = PLUGIN_DIR + "/.claude-plugin/plugin.json"
    codex_plugin_rel = PLUGIN_DIR + "/.codex-plugin/plugin.json"
    claude_plugin = load_json(root, claude_plugin_rel, report)
    codex_plugin = load_json(root, codex_plugin_rel, report)

    version = None
    if isinstance(claude_plugin, dict):
        if claude_plugin.get("name") != PLUGIN_NAME:
            report.error(claude_plugin_rel, "name must be %r" % PLUGIN_NAME)
        version = claude_plugin.get("version")
        if not isinstance(version, str) or not SEMVER_RE.match(version):
            report.error(claude_plugin_rel, "version must be SemVer, got %r" % (version,))
            version = None

    if isinstance(codex_plugin, dict):
        if codex_plugin.get("name") != PLUGIN_NAME:
            report.error(codex_plugin_rel, "name must be %r" % PLUGIN_NAME)
        if isinstance(claude_plugin, dict):
            for field in ("version", "description"):
                if codex_plugin.get(field) != claude_plugin.get(field):
                    report.error(
                        codex_plugin_rel,
                        "%s %r differs from Claude manifest %r"
                        % (field, codex_plugin.get(field), claude_plugin.get(field)),
                    )
        if codex_plugin.get("skills", "./skills/") != "./skills/":
            report.error(codex_plugin_rel, "skills must be './skills/'")
        interface = codex_plugin.get("interface") or {}
        short = interface.get("shortDescription", "")
        if len(short) > 30:
            report.error(codex_plugin_rel, "interface.shortDescription longer than 30 characters")
        prompts = interface.get("defaultPrompt", [])
        if isinstance(prompts, list) and len(prompts) > 3:
            report.error(codex_plugin_rel, "interface.defaultPrompt allows at most three prompts")

    if isinstance(claude_market, dict):
        where = ".claude-plugin/marketplace.json"
        if claude_market.get("name") != MARKETPLACE_NAME:
            report.error(where, "name must be %r" % MARKETPLACE_NAME)
        if not (claude_market.get("owner") or {}).get("name"):
            report.error(where, "owner.name is required")
        entries = claude_market.get("plugins") or []
        names = [entry.get("name") for entry in entries if isinstance(entry, dict)]
        if PLUGIN_NAME not in names:
            report.error(where, "no plugin entry named %r" % PLUGIN_NAME)
        for entry in entries:
            if not isinstance(entry, dict):
                report.error(where, "plugin entry is not an object")
                continue
            source = entry.get("source")
            _check_source(root, where, entry.get("name"), source, report)
            if "version" in entry and version and entry["version"] != version:
                report.error(where, "entry version %r differs from plugin.json %r" % (entry["version"], version))
            elif "version" in entry:
                report.warn(where, "version is set in the marketplace entry; keep it only in plugin.json")

    if isinstance(codex_market, dict):
        where = ".agents/plugins/marketplace.json"
        if codex_market.get("name") != MARKETPLACE_NAME:
            report.error(where, "name must be %r" % MARKETPLACE_NAME)
        entries = codex_market.get("plugins") or []
        if PLUGIN_NAME not in [e.get("name") for e in entries if isinstance(e, dict)]:
            report.error(where, "no plugin entry named %r" % PLUGIN_NAME)
        for entry in entries:
            if isinstance(entry, dict):
                source = entry.get("source") or {}
                path = source.get("path") if isinstance(source, dict) else None
                _check_source(root, where, entry.get("name"), path, report)
    return version


def _check_source(root, where, name, source, report):
    if not isinstance(source, str) or not source.startswith("./") or ".." in source.split("/"):
        report.error(where, "source of %r must be a './' path without '..'" % name)
        return
    target = os.path.normpath(os.path.join(root, source))
    manifest = load_json(root, os.path.join(source, ".claude-plugin", "plugin.json"), Report())
    if not os.path.isdir(target):
        report.error(where, "source %r of %r does not exist" % (source, name))
    elif isinstance(manifest, dict) and manifest.get("name") != name:
        report.error(where, "entry %r does not match manifest name %r" % (name, manifest.get("name")))


def check_kit(root, report):
    where = PLUGIN_DIR + "/shared/kit.json"
    kit = load_json(root, where, report)
    if not isinstance(kit, dict):
        return
    current = kit.get("kit_version")
    minimum = kit.get("min_supported_kit_version")
    if not isinstance(current, int) or not isinstance(minimum, int) or current < 1:
        report.error(where, "kit_version and min_supported_kit_version must be positive integers")
    elif minimum > current:
        report.error(where, "min_supported_kit_version is above kit_version")

    rules = kit.get("rules")
    declared = {}
    if not isinstance(rules, list) or not rules:
        report.error(where, "rules must be a non-empty list")
    else:
        for rule in rules:
            if not isinstance(rule, dict) or not RULE_ID_RE.match(str(rule.get("id", ""))):
                report.error(where, "rule %r needs an id like BD-NAME or SR-NAME" % (rule,))
                continue
            if rule.get("loosenable") not in LOOSENABLE_VALUES:
                report.error(where, "rule %s: loosenable must be one of %s" % (rule["id"], ", ".join(LOOSENABLE_VALUES)))
            if rule["id"] in declared:
                report.error(where, "rule %s is listed twice" % rule["id"])
            declared[rule["id"]] = rule.get("loosenable")

    topics = kit.get("routine_topic_skills")
    if not isinstance(topics, list) or any(item not in ROUTINE_SKILLS for item in topics):
        report.error(where, "routine_topic_skills must list routine skills (%s)" % ", ".join(ROUTINE_SKILLS))
    phrases = kit.get("loosening_phrases")
    if not isinstance(phrases, list) or any(not isinstance(item, str) or not item.strip() for item in phrases):
        report.error(where, "loosening_phrases must be a list of non-empty strings")

    if declared:
        _check_rule_tables(root, declared, report)


def _check_rule_tables(root, declared, report):
    where = PLUGIN_DIR + "/shared/risk-and-release.md"
    path = os.path.join(root, where)
    if not os.path.isfile(path):
        report.error(where, "missing; it must hold the rule tables mirrored in kit.json")
        return
    documented = {}
    for line in read_text(path).splitlines():
        match = RULE_ROW_RE.match(line.strip())
        if match:
            documented[match.group(1)] = match.group(2).strip().replace(" ", "-")
    for rule_id in sorted(set(declared) | set(documented)):
        if rule_id not in documented:
            report.error(where, "rule %s is in kit.json but not in the tables" % rule_id)
        elif rule_id not in declared:
            report.error(where, "rule %s is in the tables but not in kit.json" % rule_id)
        elif documented[rule_id] != declared[rule_id]:
            report.error(where, "rule %s is %r in the tables but %r in kit.json"
                         % (rule_id, documented[rule_id], declared[rule_id]))


def check_changelog(root, version, report):
    if not version:
        return
    path = os.path.join(root, "CHANGELOG.md")
    if not os.path.isfile(path):
        report.error("CHANGELOG.md", "missing")
        return
    pattern = re.compile(r"^##\s+\[?%s\]?(\s|$)" % re.escape(version), re.MULTILINE)
    if not pattern.search(read_text(path)):
        report.error("CHANGELOG.md", "no '## %s' entry for the plugin version" % version)


# --------------------------------------------------------------------------
# Skills


def check_skills(root, report, allow_missing):
    skills_dir = os.path.join(root, PLUGIN_DIR, "skills")
    present = set()
    if os.path.isdir(skills_dir):
        present = {name for name in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, name))}
    for name in sorted(present - set(SKILL_BUDGETS)):
        report.error(rel(root, os.path.join(skills_dir, name)), "skill without a word budget in check.py")
    for name in sorted(SKILL_BUDGETS):
        path = os.path.join(skills_dir, name, "SKILL.md")
        where = rel(root, path)
        if not os.path.isfile(path):
            if allow_missing:
                report.note(where, "not yet written")
            else:
                report.error(where, "missing")
            continue
        _check_skill_file(path, where, name, report)


def _check_skill_file(path, where, folder, report):
    text = read_text(path)
    lines, body = split_front_matter(text)
    if lines is None:
        report.error(where, "front matter missing (file must start with '---')")
        return
    data, problems = parse_front_matter(lines)
    for problem in problems:
        report.error(where, "front matter: %s" % problem)
    for key in data:
        if key not in ALLOWED_SKILL_KEYS:
            report.error(where, "front matter key %r is not portable (allowed: %s)" % (key, ", ".join(ALLOWED_SKILL_KEYS)))
    name = data.get("name", "")
    if name != folder:
        report.error(where, "name %r must equal the folder name %r" % (name, folder))
    if name and (not NAME_RE.match(name) or len(name) > NAME_MAX_CHARS):
        report.error(where, "name %r must be lowercase letters, digits and single hyphens, at most 64 characters" % name)
    description = data.get("description", "").strip()
    if not description:
        report.error(where, "description missing")
    else:
        if len(description) > DESCRIPTION_MAX_CHARS:
            report.error(where, "description has %d characters; limit %d" % (len(description), DESCRIPTION_MAX_CHARS))
        if "<" in description or ">" in description:
            report.error(where, "description must not contain angle brackets")
        if len(description) > DESCRIPTION_AIM_CHARS:
            report.note(where, "description has %d characters; aim for at most %d"
                        % (len(description), DESCRIPTION_AIM_CHARS))
    words = len(body.split())
    budget = SKILL_BUDGETS[folder]
    if words > budget:
        report.error(where, "body has %d words; budget %d" % (words, budget))
    else:
        report.note(where, "%d of %d words" % (words, budget))


def check_budget_doc(root, report):
    where = "docs/skill-briefs.md"
    path = os.path.join(root, where)
    if not os.path.isfile(path):
        report.error(where, "missing; it must state the word budget of every skill")
        return
    found = {}
    current = None
    for line in read_text(path).splitlines():
        heading = re.match(r"^##\s+(\S+)\s*$", line)
        if heading:
            current = heading.group(1).strip("`")
            continue
        match = BUDGET_DOC_RE.search(line)
        if match and current:
            found[current] = int(match.group(1))
    for name, budget in sorted(SKILL_BUDGETS.items()):
        if name not in found:
            report.error(where, "no '**Word budget:**' line under '## %s'" % name)
        elif found[name] != budget:
            report.error(where, "budget for %s is %d; check.py says %d" % (name, found[name], budget))


def check_lean_files(root, report):
    plugin = os.path.join(root, PLUGIN_DIR)
    for directory, _dirs, files in os.walk(plugin):
        parts = rel(plugin, directory).split("/")
        if "shared" not in parts and "references" not in parts:
            continue
        for filename in files:
            if filename.endswith(".md"):
                path = os.path.join(directory, filename)
                words = len(read_text(path).split())
                if words > LEAN_FILE_WORDS:
                    report.warn(rel(root, path), "%d words; on-demand files should stay under %d" % (words, LEAN_FILE_WORDS))


def check_plugin_shape(root, report):
    plugin = os.path.join(root, PLUGIN_DIR)
    if os.path.isdir(os.path.join(plugin, "bin")):
        report.error(PLUGIN_DIR + "/bin", "a top-level bin/ makes chat surfaces refuse the plugin")
    for name in ("CLAUDE.md", "AGENTS.md"):
        if os.path.exists(os.path.join(plugin, name)):
            report.warn(PLUGIN_DIR + "/" + name, "not loaded by the clients; put instructions into skills")


# --------------------------------------------------------------------------
# Links


def _strip_code(text):
    kept = []
    in_fence = False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            in_fence = not in_fence
            kept.append("")
            continue
        kept.append("" if in_fence else INLINE_CODE_RE.sub("", line))
    return kept


def _missing_skill_target(root, target):
    """Return the skill name when target lies in a not-yet-written skill."""
    skills = os.path.join(root, PLUGIN_DIR, "skills")
    relative = os.path.relpath(target, skills).replace(os.sep, "/")
    if relative.startswith("../"):
        return None
    name = relative.split("/")[0]
    if name in SKILL_BUDGETS and not os.path.isfile(os.path.join(skills, name, "SKILL.md")):
        return name
    return None


def check_links(root, files, report, allow_missing):
    plugin_root = os.path.normpath(os.path.join(root, PLUGIN_DIR))
    for relpath in files:
        if not relpath.endswith(".md"):
            continue
        path = os.path.join(root, relpath)
        inside_plugin = os.path.normpath(path).startswith(plugin_root + os.sep)
        boundary = plugin_root if inside_plugin else os.path.normpath(root)
        try:
            text = read_text(path)
        except (OSError, UnicodeDecodeError):
            continue
        for number, line in enumerate(_strip_code(text), 1):
            for match in LINK_RE.finditer(line):
                target = match.group(1)
                if target.startswith("#") or SCHEME_RE.match(target):
                    continue
                where = "%s:%d" % (relpath, number)
                if target.startswith("/"):
                    report.error(where, "absolute link %r is not portable" % target)
                    continue
                target_path = target.split("#", 1)[0].split("?", 1)[0]
                resolved = os.path.normpath(os.path.join(os.path.dirname(path), target_path)) if target_path else path
                if _check_target(root, where, target, resolved, boundary, inside_plugin, report, allow_missing) \
                        and "#" in target:
                    _check_anchor(where, target, resolved, report)
        _check_quoted_headings(root, relpath, path, text, report)
        if inside_plugin:
            for number, line in enumerate(text.splitlines(), 1):
                for match in PLUGIN_ROOT_REF_RE.finditer(line):
                    target = match.group(1).rstrip(".,;:")
                    resolved = os.path.normpath(os.path.join(plugin_root, target))
                    _check_target(root, "%s:%d" % (relpath, number), "${CLAUDE_PLUGIN_ROOT}/" + target,
                                  resolved, plugin_root, True, report, allow_missing)


def _check_target(root, where, target, resolved, boundary, inside_plugin, report, allow_missing):
    """Report a bad link target; return True when the target exists."""
    if resolved != boundary and not resolved.startswith(boundary + os.sep):
        if inside_plugin:
            report.error(where, "link %r points outside the plugin folder, which is not installed" % target)
        else:
            report.error(where, "link %r points outside the repository" % target)
        return False
    if os.path.exists(resolved):
        return True
    skill = _missing_skill_target(root, resolved)
    if skill and allow_missing:
        report.note(where, "link %r targets skill %r, not yet written" % (target, skill))
    else:
        report.error(where, "link %r does not resolve" % target)
    return False


def _normalize_heading(text):
    return " ".join(text.replace("`", "").replace("*", "").split()).lower()


def _slug(text):
    """GitHub's heading anchor: lower case, punctuation dropped, spaces to hyphens."""
    text = text.replace("`", "").replace("*", "").strip().lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")


def markdown_headings(path):
    """Return (normalized heading texts, anchors) of a Markdown file."""
    names, anchors, seen = set(), set(), {}
    try:
        lines = _strip_code(read_text(path))
    except (OSError, UnicodeDecodeError):
        return names, anchors
    for line in lines:
        match = HEADING_RE.match(line)
        if not match:
            continue
        names.add(_normalize_heading(match.group(2)))
        slug = _slug(match.group(2))
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        anchors.add(slug if count == 0 else "%s-%d" % (slug, count))
    return names, anchors


def _check_anchor(where, target, resolved, report):
    if not resolved.endswith(".md") or not os.path.isfile(resolved):
        return
    anchor = target.split("#", 1)[1]
    if anchor and anchor not in markdown_headings(resolved)[1]:
        report.error(where, "link %r names a section that does not exist" % target)


def _check_quoted_headings(root, relpath, path, text, report):
    """'"<Heading>" in [x](file.md)' must name a heading of file.md."""
    joined = "\n".join(_strip_code(text))
    found = [(m.start(), m.group(1), m.group(2)) for m in QUOTED_BEFORE_RE.finditer(joined)]
    found += [(m.start(), m.group(2), m.group(1)) for m in QUOTED_AFTER_RE.finditer(joined)]
    for offset, heading, target in found:
        if SCHEME_RE.match(target) or target.startswith("/"):
            continue
        target_path = target.split("#", 1)[0]
        if not target_path.endswith(".md"):
            continue
        resolved = os.path.normpath(os.path.join(os.path.dirname(path), target_path))
        if not os.path.isfile(resolved):
            continue  # reported by the link check
        if _normalize_heading(heading) not in markdown_headings(resolved)[0]:
            where = "%s:%d" % (relpath, joined.count("\n", 0, offset) + 1)
            report.error(where, "%r names no heading of %s" % (heading, rel(root, resolved)))


def check_fixed_prompts(root, files, report):
    """A fenced block that starts with a fixed prompt lives only in its owner."""
    for relpath in files:
        if not relpath.endswith(".md") or relpath in PROMPT_OWNERS:
            continue
        in_fence = False
        first = False
        for number, line in _text_lines(root, relpath):
            if FENCE_RE.match(line):
                in_fence = not in_fence
                first = in_fence
                continue
            if in_fence and first and line.strip():
                first = False
                if line.strip().startswith(PROMPT_LEAD):
                    report.error("%s:%d" % (relpath, number),
                                 "copy of a fixed prompt; link %s instead" % " or ".join(PROMPT_OWNERS))


# --------------------------------------------------------------------------
# Files, symlinks, denylist


def list_files(root):
    """Tracked and new (not ignored) files, relative, '/'-separated."""
    if os.path.isdir(os.path.join(root, ".git")):
        try:
            output = subprocess.run(
                ["git", "-C", root, "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                check=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            ).stdout.decode("utf-8")
            return sorted({item for item in output.split("\0") if item and os.path.lexists(os.path.join(root, item))})
        except (OSError, subprocess.CalledProcessError):
            pass
    found = []
    for directory, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for filename in files:
            found.append(rel(root, os.path.join(directory, filename)))
    return sorted(found)


def check_symlinks(root, report):
    for directory, dirs, files in os.walk(root):
        for name in list(dirs) + files:
            path = os.path.join(directory, name)
            if os.path.islink(path):
                report.error(rel(root, path), "symlinks are not allowed; ship real files")
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not os.path.islink(os.path.join(directory, d))]


def load_denylist(path):
    terms = []
    for line in read_text(path).splitlines():
        term = line.strip()
        if term and not term.startswith("#"):
            terms.append(term)
    return terms


def _term_pattern(term):
    escaped = re.escape(term)
    prefix = r"(?<![A-Za-z0-9])" if re.match(r"\w", term[0]) else ""
    suffix = r"(?![A-Za-z0-9])" if re.match(r"\w", term[-1]) else ""
    return re.compile(prefix + escaped + suffix, re.IGNORECASE)


def _text_lines(root, relpath):
    """Yield (number, line) of a text file; nothing for binaries and links."""
    path = os.path.join(root, relpath)
    if os.path.islink(path) or not os.path.isfile(path):
        return
    with open(path, "rb") as handle:
        raw = handle.read()
    if b"\0" in raw[:8192]:
        return
    for number, line in enumerate(raw.decode("utf-8", errors="replace").splitlines(), 1):
        yield number, line


def check_builtin_patterns(root, files, report):
    for relpath in files:
        for line_number, line in _text_lines(root, relpath):
            for kind, pattern in BUILTIN_PATTERNS:
                if pattern.search(line):
                    report.error("%s:%d" % (relpath, line_number), "contains a %s; never commit one" % kind)


def check_denylist(root, files, report, environ, require=False):
    denylist = environ.get(DENYLIST_ENV, "").strip()
    if not denylist:
        if require:
            report.error("confidentiality", "%s not set; the denylist scan is required" % DENYLIST_ENV)
        else:
            report.note("confidentiality", "%s not set; denylist scan skipped" % DENYLIST_ENV)
        return
    denylist_path = os.path.abspath(os.path.expanduser(denylist))
    if not os.path.isfile(denylist_path):
        report.error("confidentiality", "%s points to a missing file" % DENYLIST_ENV)
        return
    patterns = [(index + 1, _term_pattern(term)) for index, term in enumerate(load_denylist(denylist_path))]
    if not patterns:
        if require:
            report.error("confidentiality", "denylist is empty; the denylist scan is required")
        else:
            report.warn("confidentiality", "denylist is empty")
        return
    hits = 0
    for relpath in files:
        if os.path.abspath(os.path.join(root, relpath)) == denylist_path:
            continue
        for number, pattern in patterns:
            if pattern.search(relpath):
                report.error(relpath, "file path matches denylist term #%d" % number)
                hits += 1
        for line_number, line in _text_lines(root, relpath):
            for number, pattern in patterns:
                if pattern.search(line):
                    report.error("%s:%d" % (relpath, line_number), "matches denylist term #%d" % number)
                    hits += 1
    if not hits:
        report.note("confidentiality", "%d denylist terms, no match in %d files" % (len(patterns), len(files)))


# --------------------------------------------------------------------------


def run_checks(root, allow_missing=False, environ=None, require_denylist=False):
    environ = os.environ if environ is None else environ
    root = os.path.abspath(root)
    report = Report()
    files = list_files(root)
    version = check_manifests(root, report)
    check_kit(root, report)
    check_changelog(root, version, report)
    check_skills(root, report, allow_missing)
    check_budget_doc(root, report)
    check_lean_files(root, report)
    check_plugin_shape(root, report)
    check_links(root, files, report, allow_missing)
    check_fixed_prompts(root, files, report)
    check_symlinks(root, report)
    check_builtin_patterns(root, files, report)
    check_denylist(root, files, report, environ, require=require_denylist)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check the cessy-plugins repository.")
    parser.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        help="repository root (default: parent of scripts/)")
    parser.add_argument("--allow-missing", action="store_true",
                        help="report skills that are not yet written as notes, not errors")
    parser.add_argument("--require-denylist", action="store_true",
                        help="treat a missing or empty %s as an error (used in CI)" % DENYLIST_ENV)
    parser.add_argument("--quiet", action="store_true", help="print only warnings and errors")
    args = parser.parse_args(argv)
    if not os.path.isdir(args.root):
        parser.error("root %r is not a directory" % args.root)

    report = run_checks(args.root, allow_missing=args.allow_missing,
                        require_denylist=args.require_denylist)
    if not args.quiet:
        for line in report.notes:
            print("NOTE  " + line)
    for line in report.warnings:
        print("WARN  " + line)
    for line in report.errors:
        print("ERROR " + line)
    print("%d error(s), %d warning(s)" % (len(report.errors), len(report.warnings)))
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
