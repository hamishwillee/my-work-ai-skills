# px4-docs-drift

> **Work in progress (WIP).**
> The script works, but the full skill hasn't been run end to end, `ignore.yaml` hasn't been reviewed, and the CI job in `references/ci.md` is only a plan.

A Claude Code skill that finds [PX4-Autopilot](https://github.com/PX4/PX4-Autopilot) docs that no longer match the source tree.

A script does the finding, without AI: items missing from the docs, documented commands that no longer exist, wrong airframe numbers, pages whose source has changed, and new items missing from the release notes.
Claude then triages the findings, drafts fixes, and proposes new checks for things that nothing checks yet.

## Skill structure

```
px4-docs-drift/
├── SKILL.md                    # how to run, triage, extend and report
├── checks.yaml                 # what is checked
├── ignore.yaml                 # accepted exceptions, each with a reason
├── scripts/
│   ├── docs_drift.py           # the checker
│   └── test_docs_drift.py
└── references/
    ├── adding-checks.md
    └── ci.md                   # running it in PX4's CI, with Copilot or Claude
```

## Installing

```bash
ln -s ~/github/hamishwillee/my-work-ai-skills/UAV/PX4/px4-docs-drift ~/.claude/skills/px4-docs-drift
```

Needs Python 3 with `pyyaml`, and a clone of PX4-Autopilot with full history and the `Tools/simulation/gz` submodule.

## Using

```
/px4-docs-drift
```

Or run only the script, which takes about 15 seconds:

```bash
python3 scripts/docs_drift.py --repo ~/github/PX4/PX4-Autopilot --since v1.18.0
```

## Ignoring a finding

Add it to `ignore.yaml` with a reason.
An entry can cover an item, one specific commit, everything up to a commit, or a limited time.
Entries that no longer match anything are reported, so the list doesn't grow stale.
