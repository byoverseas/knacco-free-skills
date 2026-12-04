# Hebrew Copy Checker (בודק קופי בעברית)

Write and check Hebrew marketing copy for Israeli readers: natural wording, final letters, gershayim, shekel prices, Israeli phone numbers, right-to-left layout and the advertisement label on promotional email.

Installation is described in the [repository README](../../README.md#installation).

## First use

Give your agent a Hebrew text, or a brief in any language, and say where it will appear: a post, an email or a page. It writes or edits the Hebrew, runs the check and reports what it changed.

The tool also runs from a terminal, inside this folder:

```sh
python3 tools/hebrew_copy_check.py --example > sample.txt
python3 tools/hebrew_copy_check.py sample.txt --kind email --promotional
```

## Contents

| Path | Use |
| --- | --- |
| `SKILL.md` | The instructions your agent loads |
| `GUIDE.md` | The full method |
| `references/` | Reference notes: writing Hebrew that reads as Hebrew, Israeli formats and marks, and the rule on promotional email |
| `tools/` | `hebrew_copy_check.py` |
| `agents/openai.yaml` | Display details for Codex |

## Requirements

Python 3.9 or newer for the included tool (standard library only). The tool checks form and layout. Its wording findings are notes for the writer to judge, and nothing in it is legal advice.

## Licence and reuse

MIT licence. Free to use, change and share, including in paid client work. Keep the
copyright and licence notice with any copy you pass on.

What you make with it stays yours. Nothing here claims any right over your output, your
data or your brand.
