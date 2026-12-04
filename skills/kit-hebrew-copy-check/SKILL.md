---
name: kit-hebrew-copy-check
description: "Write and check Hebrew marketing copy for Israeli readers: natural wording, final letters, gershayim, shekel prices, Israeli phone numbers, right-to-left layout and the advertisement label on promotional email."
---

# Hebrew Copy Checker (בודק קופי בעברית)

For posts, emails, landing pages and product text written in Hebrew for readers in Israel. The skill writes or edits the copy as Hebrew, not as translated English, then runs a local check for the mistakes Israeli readers notice first.

Status: **v1.0** | Category: **Skills** | Price: **Free**

Read [the guide](GUIDE.md) before the first edit. Run the tool from this folder. Keep your texts in your own workspace.

## What this skill does

1. Writes or rewrites the text in everyday Hebrew: short sentences, verbs first, no word-for-word English structures.
2. Formats prices in shekels, dates, hours and Israeli phone numbers one way through the whole text.
3. Checks spelling points a spell checker misses: a regular letter where a final letter belongs, straight quote marks in abbreviations, a prefix letter cut off from a number or a Latin word.
4. Checks a promotional email for the label פרסומת in the subject, a way to unsubscribe and the sender's contact detail.
5. Flags lines that will display left-to-right because they start with a Latin word.

## Route

- **Write new copy** → `GUIDE.md` steps 1 to 3, then run the check.
- **Edit a translation** → `references/translated-hebrew.md`, rewrite, then run the check.
- **Check a text** → `python3 tools/hebrew_copy_check.py copy.txt`.
- **Check a promotional email** → first line is the subject: `python3 tools/hebrew_copy_check.py email.txt --kind email --promotional`.
- **Prices, dates, phones** → `references/israeli-formats.md`.
- **Email rules** → `references/israeli-email-rules.md`.
- **See the tool at work** → `python3 tools/hebrew_copy_check.py --example > sample.txt`, then check `sample.txt`.

## Rules that are not negotiable

- Hebrew is written as Hebrew. A sentence that only makes sense once translated back to English is rewritten.
- Brand names, product names, code and web addresses stay as the owner wrote them.
- One price form in a text: either ₪249 or 249 ש״ח.
- Every error from the tool is fixed or answered in one line before the text is delivered. Warnings and notes are judged one by one.
- The tool checks form, not law. The email reference describes common practice in Israel and is not legal advice.
- No fact, price, date or promise is added that the owner did not supply.

## Files

| File | Use |
|---|---|
| `GUIDE.md` | The four steps, with examples before and after |
| `references/translated-hebrew.md` | The marks of translated Hebrew and how to rewrite each |
| `references/israeli-formats.md` | Shekel prices, VAT wording, dates, hours, phone numbers, addresses |
| `references/israeli-email-rules.md` | What a promotional email to Israeli readers carries |
| `tools/hebrew_copy_check.py` | The local check: errors, warnings and notes by line; exit 1 on errors |
