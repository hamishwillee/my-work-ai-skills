# Running it in PX4's CI

This is a plan. None of it has been run in PX4's CI.
The script, `checks.yaml` and `ignore.yaml` would move to `Tools/ci/docs_drift/`, so that a pull request can change a check and the docs together.

## When

| Part | When | AI |
| --- | --- | --- |
| Script, new findings only | Every pull request | No |
| Script and AI triage | Every two months, and at the first beta of a release | Yes |

```yaml
on:
  schedule:
    - cron: '0 6 1 */2 *'     # 1 January, March, May...
  push:
    tags: ['v*-beta1']        # before a release, with time to fix what it finds
  workflow_dispatch:
```

The checkout needs `fetch-depth: 0`, `fetch-tags: true`, and the `Tools/simulation/gz` submodule.

## Pull requests

Run the script on the base and the head, and show only what the pull request adds:

```sh
docs_drift.py --repo base --json base.json
docs_drift.py --repo head --baseline base.json
```

Post it as a comment, not a failure.
Use the checks and script from the base, because a fork's pull request can change its own copy.
Leave out `changed` findings here: a pull request that touches the source would nearly always report itself.

## AI triage

The AI job gets the findings JSON and a read-only checkout, and writes a report.
A separate job posts that report as one issue, which is updated on each run.
Docs fixes and new ignore entries are proposed in the issue, and a person makes the pull request.

Skip the AI job when the script finds nothing.

### Option 1: Copilot

Copilot CLI runs in GitHub Actions with the workflow's own token.
It isn't automatically free for an organisation:

- With `GITHUB_TOKEN` in an organisation's repository, usage is [billed to the organisation](https://docs.github.com/en/copilot/concepts/agent-capabilities/agent-powered-workflows-and-operations/copilot-cli-in-github-actions). An owner has to enable "Allow use of Copilot CLI billed to the organization".
- [Free Copilot Pro for open source maintainers](https://docs.github.com/en/copilot/how-tos/copilot-on-github/set-up-copilot/enable-copilot/set-up-for-teachers-and-os-maintainers) belongs to a person, not a project. A workflow can use it through that person's access token, which ties the job to them and uses their allowance.

So ask a PX4 organisation owner whether PX4 has sponsored Copilot credits.
If it does, this is the cheapest option:

```yaml
permissions:
  contents: read
  copilot-requests: write
steps:
  - run: npm install -g @github/copilot
  - run: copilot -p "$(cat Tools/ci/docs_drift/triage.md)" -s --allow-tool='shell(git log:*)' --allow-tool='shell(git show:*)' > report.md
    env:
      GITHUB_TOKEN: ${{ github.token }}
```

GitHub recommends [Agentic Workflows](https://github.com/github/gh-aw) over calling the CLI directly, for its extra safeguards.

### Option 2: Claude on Amazon Bedrock

PX4 already does this for pull request reviews (`.github/workflows/pr-ai-review.yml`), so the account, sign-in and hardening exist.
The `px4-ai-review` role only accepts that workflow file, so this needs its own role, or a change to that role's trust policy.
Usage is paid for by the same account, and that workflow already records the cost of each run.

### Option 3: run it from a maintainer's own Claude Code

`/px4-docs-drift`, by hand or as a scheduled task.
No setup in PX4, but it depends on one person.

### Which

Start with option 3, to find out whether the findings are worth having.
Then use option 1 if PX4 has Copilot credits, or option 2 if not.
The prompt and the findings file are the same for each, so changing later is cheap.
