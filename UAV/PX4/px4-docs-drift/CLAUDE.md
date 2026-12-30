# Project conventions

## Line breaks in markdown

Use semantic (sentence) line breaks in every markdown file in this repo, not fixed-width hard wraps.
Break after each sentence, not at an arbitrary column — a paragraph is one sentence per line, not one 80-character line wrapped mid-sentence.
This makes diffs land on the sentence that actually changed instead of reflowing the whole paragraph.

Exceptions: table rows and YAML frontmatter values stay on one line each (markdown tables and YAML don't tolerate a mid-cell break), and fenced code blocks are left exactly as their source formats them.

## Editing this skill

- `scripts/docs_drift.py` holds the mechanism, and `checks.yaml` holds what is checked. A new list to check should need only a `checks.yaml` entry.
- A check that finds no source items or matches nothing on its pages must report `broken`, never pass. Keep it that way: a moved folder would otherwise look like clean docs.
- Never add an entry to `ignore.yaml` that the user hasn't approved.
- Run `python3 -m unittest discover -s scripts` after changing the script, and the whole check set against a clone after changing `checks.yaml`.
