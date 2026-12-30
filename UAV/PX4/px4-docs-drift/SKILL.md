---
name: px4-docs-drift
description: (WIP) Finds PX4-Autopilot docs that no longer match the source tree — vehicles, worlds, plugins, boards and drivers missing from the docs, documented commands with no build target, wrong airframe numbers, pages whose source has changed since they were written, and new folders that nothing checks. Runs a script first, then triages what it finds, drafts fixes, and proposes new checks. Use when the user asks what is missing or out of date in the PX4 docs, asks for a docs drift or coverage check, or before a PX4 release. Use px4-doc-review to review a docs pull request, or to check links.
allowed-tools: Bash(python3:*) Bash(git -C:*) Bash(git log:*) Bash(git show:*) Bash(grep:*) Bash(ls:*)
---

# PX4 docs drift check

**This skill is a work in progress (WIP).**
Every time it's used, start by telling the user, before running anything:

> **px4-docs-drift is a work in progress (WIP).** The script has been run on PX4, but the full skill hasn't been run end to end, the ignore list hasn't been reviewed, and the CI job doesn't exist yet. Check its findings before acting on them.

Repeat "WIP: check before acting" on the first line of the report.
Remove this section only when the user says that the skill is finished.

The script finds candidates, and you judge them.
Don't search for drift that the script can find, and don't report a candidate without checking it.

**Read-only** until the user approves a change.
That covers the PX4 clone, `checks.yaml` and `ignore.yaml`.

## 1. Run the script

Update the clone's `main` and submodules first, or say which commit was checked.
`--since` is the last release tag, or the commit of the last run if that's more recent.

```sh
python3 ${CLAUDE_SKILL_DIR}/scripts/docs_drift.py --repo <clone> --since <ref> --json <scratch>/drift.json
```

Fix `broken` findings before anything else, because that check isn't checking anything.
The usual causes are a moved folder and a submodule that isn't checked out.

## 2. Triage

Give each finding one verdict, with the evidence:

| Finding | Check | Verdicts |
| --- | --- | --- |
| `missing` | Is it documented under another name (product name, manufacturer page)? Does it still build, and is it for users? | document, alias, ignore |
| `stale` | Was it renamed or removed, or is the build target missing? | fix the docs, fix the code |
| `value` | Which one is right? | fix the docs |
| `changed` | Read each commit's diff. Does any sentence on the page become wrong or incomplete? | update the page, no change needed |
| `uncovered` | Would a user look for it? | new check, new page, ignore |
| `unreleased` | Is it in the release notes under another name? Was it also added to an earlier release? | release note, alias, ignore |

- **`missing` isn't always a gap.** Test code, coprocessor firmware and abandoned boards don't need docs.
- **Open pull requests.** Check whether one already fixes it (`gh pr list --search`).
- **Run it when you can.** A vehicle or world that has an airframe but doesn't start shouldn't be documented as working.

## 3. Look for new kinds of drift

This is what keeps the checks useful.
Do it on every full run:

1. **Uncovered folders.** For each one, look for siblings that are already documented. If they form a list, propose a check, not only a page.
2. **Fixes made by hand.** Read the docs commits since the last run that corrected something out of date:

   ```sh
   git -C <clone> log --since=<last run> --format='%h %s' -i -E --grep='outdated|out of date|stale|missing|wrong|correct|no longer|update' -- docs/en
   ```

   For each one, ask whether a check would have caught it, and propose one if so.
3. **Lists in the docs with no check.** Look for tables whose rows match files or folders in the source.

Try each proposed check with the script before proposing it, and give its number of findings and false alarms.
`references/adding-checks.md` describes the format.

## 4. Report

In this order, leaving out empty sections:

1. One line: the WIP notice, the commit checked, and how many findings need action.
2. **Needs action**: a table of item, what is wrong, and the fix. Group items that have the same fix.
3. **Proposed ignores and aliases**, each with its reason.
4. **Proposed checks.**
5. **Not sure**: questions for the user or a maintainer.

Ask which to apply.
Make docs fixes as separate pull requests per subject, using the PX4 `commit` and `pr` skills.

When a `changed` page has been dealt with, propose a `through:` entry in `ignore.yaml` with the last commit reviewed.
Without it, any later edit to the page, even a typo fix, hides the changes before it.

## Running it in CI

See `references/ci.md`.
