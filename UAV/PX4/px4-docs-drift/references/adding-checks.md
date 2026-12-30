# Adding a check

Add an entry to `checks.yaml`, then run it alone with `--only <id>`.
Break it on purpose once (rename the item in a copy of the page) to see that it reports the problem.

## Kinds

| Kind | Reports | Use for |
| --- | --- | --- |
| `coverage` | Source items that aren't on the page | Anything where each addition has its own file, folder or list entry |
| `stale` | Names on the page that aren't in the source | Commands and targets |
| `changed` | Commits to the source since the page was last updated or reviewed | Text that a script can't check. Needs a person or AI to read it |
| `release-notes` | Items added since the last release that the release notes don't mention | One check, which reuses the source of the `coverage` checks that it lists. Needs `--since` |

A `release-notes` check accepts an item's name, its name written as words ("ducted fan"), an alias, the number of the pull request that added it, or a link to one of the `linked_pages` that names it.
With `inventory: true` it also covers new folders in the inventory.
It doesn't cover new features or parameters: those come from pull requests, not from lists of files.

## Source

- `glob`: files or folders, relative to the clone.
- `regex`: must have a group called `item`. It is matched against the path, or against the file's text with `in_file: true`. A `value` group is compared with the page when `check_value: true`.
- `name`: builds the item's name from the groups, such as `'gz_{item}'`.
- `exclude`, `exclude_content`: skip by file name, or by a regex on the file's text.
- `dirs_only`: skip files.

`stale` checks accept several sources, and `suffixes` for names that are joined together (`gz_x500` and `windy`).

## Page

- `pages`: one page is a stricter check than `docs/en/**/*.md`. Use one page when there is a list that claims to be complete.
- `find`: the text to look for, when it isn't just the item's name. Matches whole words only.
- `aliases`: items that the docs call something else.

## Alias or ignore?

Use an alias when it *is* documented, under another name.
Use `ignore.yaml` when it isn't documented, and that's right.
Set `until` when it's only right for now.

## Inventory

`inventory` lists folders whose new children are reported when no check covers them.
Add a folder when new things appear in it that users might look for.
