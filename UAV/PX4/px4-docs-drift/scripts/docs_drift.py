#!/usr/bin/env python3
"""Find PX4 docs that no longer match the source tree.

Read-only against the clone. The checks are data, in checks.yaml; accepted
exceptions are in ignore.yaml. Every finding has a stable ID, so that it can be
ignored, or compared with an earlier run.

  docs_drift.py --repo <clone>                    all checks
  docs_drift.py --repo <clone> --since v1.17.0    also list new source files
                                                  and folders no check covers,
                                                  and check the release notes
  docs_drift.py ... --json out.json               save the findings
  docs_drift.py ... --baseline old.json           only findings not in old.json
                                                  (for pull requests)

Finding types:
  missing    in the source, not on the page
  stale      on the page, not in the source
  value      on the page with the wrong value (such as an airframe number)
  changed    source changed after the page was last updated or reviewed
  uncovered  new in the source, and no check covers it (needs --since)
  unreleased new in the source, and not in the release notes (needs --since)
  broken     a check or ignore entry that no longer works

Exit status: 0, or with --strict 1 if there are findings; 2 for a bad config.
"""

import argparse
import datetime
import fnmatch
import glob
import json
import os
import re
import subprocess
import sys

try:
    import yaml
except ImportError:
    sys.exit("pyyaml is required: pip3 install --user pyyaml")

HERE = os.path.dirname(os.path.abspath(__file__))
TYPES = ["broken", "missing", "stale", "value", "changed", "uncovered", "unreleased"]


class ConfigError(Exception):
    pass


class Repo:
    def __init__(self, root):
        self.root = os.path.abspath(root)

    def git(self, *args):
        r = subprocess.run(["git", "-C", self.root, *args], capture_output=True, text=True)
        if r.returncode:
            raise ConfigError(f"git {' '.join(args[:3])}: {r.stderr.strip()[:200]}")
        return r.stdout

    def read(self, path):
        with open(os.path.join(self.root, path), encoding="utf-8", errors="replace") as f:
            return f.read()

    def glob(self, patterns):
        found = set()
        for p in as_list(patterns):
            for hit in glob.glob(os.path.join(self.root, p), recursive=True):
                found.add(os.path.relpath(hit, self.root))
        return sorted(found)

    def tree(self, ref):
        """Every file and folder at ref, including inside checked-out submodules."""
        files = set()
        for line in self.git("ls-tree", "-r", ref).splitlines():
            meta, path = line.split("\t", 1)
            _, kind, sha = meta.split()
            files.add(path)
            if kind == "commit" and os.path.exists(os.path.join(self.root, path, ".git")):
                names = self.git("-C", path, "ls-tree", "-r", "--name-only", sha).splitlines()
                files |= {f"{path}/{n}" for n in names}
        folders = set()
        for f in files:
            while "/" in f:
                f = f.rsplit("/", 1)[0]
                if f in folders:
                    break
                folders.add(f)
        return files | folders


def as_list(v):
    return [] if v is None else v if isinstance(v, list) else [v]


def finding(kind, check, item, detail, source="", page=""):
    return {"id": f"{check}/{kind}/{item}", "type": kind, "check": check, "item": item,
            "detail": detail, "source": source, "page": page}


def source_items(repo, spec, paths=None):
    """Items named by a `source` block: {name: {"path", "value", "raw"}}.

    With paths (an old tree, from Repo.tree), match those instead of the disk.
    """
    items = {}
    skip = as_list(spec.get("exclude"))
    if paths is not None and (spec.get("in_file") or spec.get("exclude_content")):
        spec = {k: v for k, v in spec.items() if k != "exclude_content"}
        if spec.get("in_file"):
            raise ConfigError("release notes can't be checked for a source that uses in_file")
    regex = re.compile(spec["regex"], re.M | re.S if spec.get("in_file") else 0)
    if paths is None:
        found = repo.glob(spec["glob"])
    else:
        globs = [glob_regex(g) for g in as_list(spec["glob"])]
        found = sorted(p for p in paths if any(g.fullmatch(p) for g in globs))
    for path in found:
        base = os.path.basename(path)
        if any(fnmatch.fnmatch(base, s) or fnmatch.fnmatch(path, s) for s in skip):
            continue
        if paths is None and spec.get("dirs_only") and not os.path.isdir(os.path.join(repo.root, path)):
            continue
        if spec.get("exclude_content") and re.search(spec["exclude_content"], repo.read(path)):
            continue
        matches = regex.finditer(repo.read(path)) if spec.get("in_file") else [regex.search(path)]
        for m in matches:
            if not m:
                continue
            groups = m.groupdict()
            for name in groups["item"].split():
                raw, name = name, spec.get("name", "{item}").format(**{**groups, "item": name})
                items.setdefault(name, {"path": path, "value": groups.get("value"), "raw": raw})
    return items


def glob_regex(pattern):
    parts = re.split(r"(\*\*/|\*)", pattern)
    return re.compile("".join({"**/": "(?:.*/)?", "*": "[^/]*"}.get(p, re.escape(p)) for p in parts))


def pages(repo, spec, exclude):
    out = {}
    for p in repo.glob(spec):
        if not any(fnmatch.fnmatch(p, e) for e in exclude):
            out[p] = repo.read(p)
    return out


def word(text):
    return re.compile(r"(?<![\w-])" + re.escape(text) + r"(?![\w-])")


def check_coverage(repo, c, exclude):
    items = source_items(repo, c["source"])
    docs = pages(repo, c["pages"], exclude)
    if not items or not docs:
        what = "source items" if not items else "pages"
        return [finding("broken", c["id"], what, f"no {what} found: has the path moved, or is a submodule not checked out?")]
    out = []
    aliases = c.get("aliases", {})
    for name in aliases:
        if name not in items:
            out.append(finding("broken", c["id"], f"alias:{name}", "alias for an item that isn't in the source"))
    for name, info in items.items():
        names = [t.format(item=name) for t in as_list(c.get("find", "{item}"))] + as_list(aliases.get(name))
        res = [word(n) for n in names]
        hits = [(p, line) for p, text in docs.items() for line in text.splitlines() if any(r.search(line) for r in res)]
        if not hits:
            out.append(finding("missing", c["id"], name, f"not found on {c.get('page_label') or ', '.join(as_list(c['pages']))}",
                               info["path"], as_list(c["pages"])[0]))
        elif c.get("check_value") and info["value"]:
            for p, line in hits:
                if line.lstrip().startswith("|") and not word(info["value"]).search(line):
                    out.append(finding("value", c["id"], name, f"the table row doesn't have {info['value']}", info["path"], p))
    return out


def check_stale(repo, c, exclude):
    known = set()
    for s in as_list(c["source"]):
        got = source_items(repo, s)
        if not got:
            return [finding("broken", c["id"], "source items", f"none found for {s['glob']}")]
        known |= set(got)
    for combo in as_list(c.get("suffixes")):
        extra = source_items(repo, combo)
        known |= {f"{k}_{e}" for k in list(known) for e in extra}
    regex = re.compile(c["regex"])
    docs = pages(repo, c["pages"], exclude)
    out, seen, matched = [], set(), False
    for p, text in docs.items():
        for n, line in enumerate(text.splitlines(), 1):
            for m in regex.finditer(line):
                matched = True
                name = m.group("item")
                if name not in known and (p, name) not in seen:
                    seen.add((p, name))
                    out.append(finding("stale", c["id"], name, f"line {n}: not in the source", "", p))
    if not matched:
        out.append(finding("broken", c["id"], "regex", "matches nothing on its pages"))
    # One name on several pages must give several findings with different IDs
    for f in out:
        if f["type"] == "stale":
            f["id"] += "@" + f["page"].removeprefix("docs/en/")
    return out


def check_changed(repo, c, ignores):
    page = c["page"]
    if not os.path.exists(os.path.join(repo.root, page)):
        return [finding("broken", c["id"], page, "the page doesn't exist")]
    sources = [s for s in as_list(c["sources"]) if repo.glob(s)]
    for s in as_list(c["sources"]):
        if s not in sources:
            return [finding("broken", c["id"], s, "the source path doesn't exist")]
    reviewed = next((i["through"] for i in ignores if i["check"] == c["id"] and i.get("through")), None)
    base = reviewed or repo.git("log", "-1", "--format=%H", "--", page).strip()
    if not base:
        return [finding("broken", c["id"], page, "no history for the page: is this a shallow clone?")]
    skip = re.compile(c.get("ignore_subjects", r"^(style|test|ci)\b"))
    log = repo.git("log", "--no-merges", "--format=%h%x09%s", f"{base}..HEAD", "--", *sources)
    out = []
    for line in log.splitlines():
        sha, subject = line.split("\t", 1)
        if not skip.search(subject):
            out.append(finding("changed", c["id"], sha, subject, ", ".join(sources), page))
    return out


def check_uncovered(repo, cfg, since):
    """New children of the inventory roots that no check's source matches."""
    covered = set()
    for c in cfg["checks"]:
        if c["kind"] == "stale":  # reads the source, but doesn't check that it's documented
            continue
        for s in as_list(c.get("source")):
            covered |= set(repo.glob(s["glob"]))
        for s in as_list(c.get("sources")):
            covered |= set(repo.glob(s))
    out = []
    for inv in cfg.get("inventory", []):
        root = inv["root"].rstrip("/")
        def children(ref):
            names = repo.git("ls-tree", "--name-only", ref, root + "/").split("\n")
            return {n for n in names if n and not any(fnmatch.fnmatch(os.path.basename(n), e) for e in as_list(inv.get("exclude")))}
        for path in sorted(children("HEAD") - children(since)):
            # covered when a check reads this path or anything inside it
            if any(p == path or p.startswith(path + "/") for p in covered):
                continue
            out.append(finding("uncovered", "inventory", path, f"new {inv['what']} since {since}", path))
    return out


def check_release_notes(repo, c, cfg, since):
    """Items added since a ref that the release notes don't mention.

    An item is mentioned by its name, by its name written as words ("ducted fan"),
    by an alias, by the number of the pull request that added it, or by a link to
    a page that names it. Only pages in `linked_pages` count for that: they should
    be about one item each, because a list page names every item.
    """
    if not os.path.exists(os.path.join(repo.root, c["page"])):
        return [finding("broken", c["id"], c["page"], "the page doesn't exist")]
    text = repo.read(c["page"])
    linked = {os.path.normpath(os.path.join(os.path.dirname(c["page"]), m)) for m in re.findall(r"\]\(([^)#\s]+\.md)", text)}
    linked = [repo.read(p) for p in repo.glob(c.get("linked_pages")) if p in linked]
    old = repo.tree(since)
    by_id = {k["id"]: k for k in cfg["checks"]}
    new = {}
    for ref in as_list(c["checks"]):
        if ref not in by_id or by_id[ref]["kind"] != "coverage":
            raise ConfigError(f"{c['id']}: {ref!r} isn't a coverage check")
        spec = by_id[ref]["source"]
        now, before = source_items(repo, spec), source_items(repo, spec, old)
        if not now:
            return [finding("broken", c["id"], ref, "no source items found")]
        extra = by_id[ref].get("aliases", {})
        # "generic" alone doesn't identify a board, but "ducted_fan" does identify a vehicle
        whole = re.search(r"\{(?!item\})", spec.get("name", ""))
        new.update({n: {**i, "raw": n if whole else i["raw"], "also": as_list(extra.get(n))} for n, i in now.items() if n not in before})
    if c.get("inventory"):
        for inv in cfg.get("inventory", []):
            for path in repo.glob(inv["root"].rstrip("/") + "/*"):
                base = os.path.basename(path)
                if any(i["path"].startswith(path + "/") for i in new.values()):
                    continue  # its contents are already listed
                if path not in old and os.path.isdir(os.path.join(repo.root, path)):
                    new.setdefault(base, {"path": path, "raw": base, "also": []})
    aliases = c.get("aliases", {})
    out = [finding("broken", c["id"], f"alias:{n}", "alias for an item that isn't new: remove it") for n in aliases if n not in new]
    for name, info in new.items():
        names = {name, info["raw"], *info["also"], *as_list(aliases.get(name))}
        names |= {re.sub(r"[_-]+", " ", n) for n in (name, info["raw"])}
        if any(re.search(word(n).pattern, text, re.I) for n in names):
            continue
        if any(word(n).search(t) for t in linked for n in (name, f"{name}_default")):
            continue
        added = repo.git("log", "--diff-filter=A", "--format=%s", "--", info["path"]).splitlines()
        pr = re.search(r"\(#(\d+)\)$", added[-1]) if added else None
        if pr and re.search(rf"(?:#|pull/){pr.group(1)}\b", text):
            continue
        out.append(finding("unreleased", c["id"], name, f"new since {since}" + (f", added by #{pr.group(1)}" if pr else ""), info["path"], c["page"]))
    return out


def load(path, key):
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if key not in data:
        raise ConfigError(f"{path}: no '{key}'")
    data[key] = data[key] or []
    return data


def validate(cfg, ignores):
    ids = [c["id"] for c in cfg["checks"]]
    if len(ids) != len(set(ids)):
        raise ConfigError("duplicate check id")
    for i in ignores:
        if i.get("check") not in ids + ["inventory"]:
            raise ConfigError(f"ignore entry for unknown check {i.get('check')!r}")
        if not i.get("reason"):
            raise ConfigError(f"ignore entry without a reason: {i}")
        if not (i.get("items") or i.get("through")):
            raise ConfigError(f"ignore entry needs 'items' or 'through': {i}")


def apply_ignores(findings, ignores, ran, today):
    """Split into (kept, ignored). Unused and expired entries become findings."""
    used, kept, ignored = set(), [], []
    for f in findings:
        entry = None
        for n, i in enumerate(ignores):
            if f["type"] == "broken" or i["check"] != f["check"] or i.get("type", f["type"]) != f["type"]:
                continue
            if i.get("page") and i["page"] != f["page"]:
                continue
            for pat in as_list(i.get("items")):
                if fnmatch.fnmatchcase(f["item"], str(pat)):
                    used.add((n, str(pat)))
                    if not (i.get("until") and str(i["until"]) < today):
                        entry = i
        if entry:
            ignored.append({**f, "reason": entry["reason"]})
        else:
            kept.append(f)
    failed = {f["check"] for f in findings if f["type"] == "broken"}
    for n, i in enumerate(ignores):
        if i["check"] in ran - failed:  # a check that found nothing can't show that an entry is unused
            for pat in as_list(i.get("items")):
                if (n, str(pat)) not in used:
                    kept.append(finding("broken", i["check"], f"ignore:{pat}", "ignore entry matches nothing now: remove it"))
    return kept, ignored


def run(repo, cfg, ignores, only=None, since=None, today=None):
    exclude = cfg.get("exclude_pages", [])
    found, ran = [], set()
    for c in cfg["checks"]:
        if only and c["id"] not in only:
            continue
        if c["kind"] == "release-notes" and not since:
            if only:
                raise ConfigError(f"{c['id']} needs --since")
            continue
        ran.add(c["id"])
        kind = c["kind"]
        if kind == "coverage":
            found += check_coverage(repo, c, exclude)
        elif kind == "stale":
            found += check_stale(repo, c, exclude)
        elif kind == "changed":
            found += check_changed(repo, c, ignores)
        elif kind == "release-notes":
            found += check_release_notes(repo, c, cfg, since)
        else:
            raise ConfigError(f"{c['id']}: unknown kind {kind!r}")
    if since and not only:
        ran.add("inventory")
        found += check_uncovered(repo, cfg, since)
    unique = {f["id"]: f for f in found}
    return apply_ignores(list(unique.values()), ignores, ran, today or datetime.date.today().isoformat())


def report(kept, ignored, show_ignored):
    lines = [f"{len(kept)} findings, {len(ignored)} ignored"]
    for t in TYPES:
        group = [f for f in kept if f["type"] == t]
        if group and t == "changed":
            lines += ["", f"## changed ({len(group)} commits)"]
            for check in dict.fromkeys(f["check"] for f in group):
                commits = [f for f in group if f["check"] == check]
                lines += ["", f"{check}: `{commits[0]['page']}`, {len(commits)} commits to {commits[0]['source']}", ""]
                lines += [f"- `{f['item']}` {f['detail']}" for f in commits]
        elif group:
            lines += ["", f"## {t} ({len(group)})", "", "| Check | Item | Detail | Source | Page |", "| --- | --- | --- | --- | --- |"]
            for f in group:
                cells = [f["check"], f"`{f['item']}`", f["detail"], f["source"], f["page"]]
                lines.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    if show_ignored and ignored:
        lines += ["", f"## ignored ({len(ignored)})", ""] + [f"- `{f['id']}`: {f['reason']}" for f in ignored]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default=".")
    ap.add_argument("--checks", default=os.path.join(HERE, "..", "checks.yaml"))
    ap.add_argument("--ignore", default=os.path.join(HERE, "..", "ignore.yaml"))
    ap.add_argument("--only", action="append", help="run just this check (repeatable)")
    ap.add_argument("--since", help="ref to compare the inventory with, such as the last release tag")
    ap.add_argument("--json", help="also write the findings here")
    ap.add_argument("--baseline", help="findings JSON from another run: report only what isn't in it")
    ap.add_argument("--show-ignored", action="store_true")
    ap.add_argument("--strict", action="store_true", help="exit 1 if there are findings")
    a = ap.parse_args(argv)
    try:
        cfg, ign = load(a.checks, "checks"), load(a.ignore, "ignore")["ignore"]
        validate(cfg, ign)
        unknown = set(a.only or []) - {c["id"] for c in cfg["checks"]}
        if unknown:
            raise ConfigError(f"unknown check: {', '.join(sorted(unknown))}")
        kept, ignored = run(Repo(a.repo), cfg, ign, a.only, a.since)
    except (ConfigError, KeyError, re.error) as e:
        print(f"docs_drift: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(kept, f, indent=1)
    if a.baseline:
        with open(a.baseline, encoding="utf-8") as f:
            old = {x["id"] for x in json.load(f)}
        kept = [f for f in kept if f["id"] not in old]
    print(report(kept, ignored, a.show_ignored))
    return 1 if a.strict and kept else 0


if __name__ == "__main__":
    sys.exit(main())
