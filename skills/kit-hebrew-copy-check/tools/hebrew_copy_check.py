#!/usr/bin/env python3
"""Check Hebrew marketing copy for the mistakes that Israeli readers notice.

Standard library only. Reads a UTF-8 text or Markdown file (or standard input)
and reports findings by line. Exit code 0: no errors; 1: errors found; 2: bad input.

  python3 hebrew_copy_check.py copy.txt
  python3 hebrew_copy_check.py copy.txt --kind email-subject --promotional
  python3 hebrew_copy_check.py --example > copy.txt
"""
import argparse
import json
import re
import sys

HEB = "א-ת"
NIQQUD = re.compile("[֑-ֽֿ-ׇ]")
FINAL = {"כ": "ך", "מ": "ם", "נ": "ן", "פ": "ף", "צ": "ץ"}
FINALS = "ךםןףץ"

EXAMPLE = """פרסומת: 40% הנחה על כל החנות
שלום רב,
המבצע שלנו מתחיל ב-27 בנובמבר ונגמר ב 31 בדצמבר.
מחיר: 149 ש"ח במקום ₪ 249 (כולל מע"מ).
לפרטים: 0501234567 או info@example.co.il
הקורס כולל 12 שיעורים , מדריך PDF ותמיכה ב WhatsApp.
הכי משתלמ בשוק!!!
להסרה מרשימת התפוצה לחצו כאן.
"""


def finding(level, line, rule, text, fix):
    return {"level": level, "line": line, "rule": rule, "text": text, "fix": fix}


def check_line(n, line, out):
    # 1. Regular letter where a final letter belongs.
    for m in re.finditer(rf"[{HEB}]+", line):
        word = m.group(0)
        if len(word) > 1 and word[-1] in FINAL:
            nxt = line[m.end(): m.end() + 1]
            if nxt in ("'", "׳", '"', "״"):
                continue  # abbreviation such as מ' or צ'
            if word[-1] == "פ":
                out.append(finding("note", n, "final-letter", word,
                                   f"Ends in פ. Correct in a foreign word or name; otherwise write {word[:-1]}ף."))
            else:
                out.append(finding("error", n, "final-letter", word,
                                   f"Write {word[:-1]}{FINAL[word[-1]]}."))
        # 2. Final letter inside a word.
        for i, ch in enumerate(word[:-1]):
            if ch in FINALS:
                out.append(finding("error", n, "final-letter-inside", word,
                                   f"The final letter {ch} is inside the word."))
                break
    # 3. Straight quote marks in Hebrew abbreviations.
    for m in re.finditer(rf'[{HEB}]+"[{HEB}]', line):
        out.append(finding("warn", n, "gershayim", m.group(0),
                           "Use gershayim (״) in a Hebrew abbreviation: " + m.group(0).replace('"', "״") + "."))
    for m in re.finditer(rf"[{HEB}]'(?![{HEB}])", line):
        out.append(finding("note", n, "geresh", m.group(0), "Use geresh (׳) in place of the straight apostrophe."))
    # 4. Shekel sign and amount.
    for m in re.finditer(r"₪\s+\d", line):
        out.append(finding("warn", n, "shekel-space", m.group(0), "No space between ₪ and the amount: ₪249."))
    signs = set(re.findall(r"₪|ש[\"״]ח|שקלים|שקל(?!ים)", line))
    if len({("₪" if s == "₪" else "word") for s in signs}) > 1:
        out.append(finding("warn", n, "shekel-mixed", " / ".join(sorted(signs)),
                           "One line mixes ₪ with ש״ח. Choose one form for the whole text."))
    # 5. Prefix letter joined to a number or a Latin word without a maqaf.
    for m in re.finditer(rf"(?<![{HEB}])([בלמהוכש])\s+(\d|[A-Za-z])", line):
        out.append(finding("error", n, "prefix-space", m.group(0),
                           f"A prefix letter is joined with a hyphen: {m.group(1)}-{m.group(2)}…"))
    # 6. Punctuation.
    for m in re.finditer(r"\s+[,.;:!?](?!\S*[/@])", line):
        out.append(finding("error", n, "space-before-mark", line[max(0, m.start() - 8): m.end()],
                           "No space before a punctuation mark."))
    if re.search(r"[!?]{2,}", line):
        out.append(finding("warn", n, "repeated-marks", re.search(r"[!?]{2,}", line).group(0),
                           "One mark is enough."))
    if "  " in line.strip():
        out.append(finding("note", n, "double-space", "", "Two spaces in a row."))
    # 7. Vowel points.
    if NIQQUD.search(line):
        out.append(finding("note", n, "niqqud", "", "The line holds vowel points. Keep them only where a word would be misread."))
    # 8. Israeli phone numbers.
    for m in re.finditer(r"(?<![\d-])0(5\d|[23489]|7\d)\d{7}(?!\d)", line):
        raw = m.group(0)
        cut = 3 if raw[1] in "57" else 2
        out.append(finding("warn", n, "phone-format", raw,
                           f"Write {raw[:cut]}-{raw[cut:cut + 3]}-{raw[cut + 3:]} so it reads at a glance."))
    # 9. Direction: a line that starts with a Latin letter or a digit takes left-to-right direction in many editors.
    stripped = line.lstrip("#*->• \t")
    if stripped and re.search(rf"[{HEB}]", stripped) and re.match(r"[A-Za-z]", stripped):
        out.append(finding("note", n, "direction", stripped[:24],
                           "The line starts with a Latin word. Set the paragraph direction to right-to-left, or start with a Hebrew word."))


def check_subject(subject, promotional, out):
    if promotional and not subject.lstrip().startswith("פרסומת"):
        out.append(finding("error", 1, "ad-label", subject[:40],
                           "A promotional email subject in Israel starts with the word פרסומת. See references/israeli-email-rules.md."))
    if subject.count(":") > 1:
        out.append(finding("warn", 1, "two-colons", subject[:40], "Two colons in one subject. Use a dash after the label's colon."))
    if len(subject) > 60:
        out.append(finding("note", 1, "subject-length", str(len(subject)), "Over 60 characters. Phones cut the end."))


def check_email_body(lines, promotional, out):
    if not promotional:
        return
    text = "\n".join(lines)
    if not re.search(r"הסר|להסיר|ביטול הרשמה|לבטל את ההרשמה|unsubscribe", text, re.I):
        out.append(finding("error", len(lines), "opt-out", "",
                           "No way to unsubscribe is named. A promotional email needs one."))
    if not re.search(r"@|\d{2,3}-\d{3}-?\d{4}", text):
        out.append(finding("warn", len(lines), "sender-contact", "",
                           "No contact detail of the sender is shown."))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", nargs="?", help="UTF-8 text file; standard input when omitted")
    p.add_argument("--kind", choices=["text", "email", "email-subject"], default="text")
    p.add_argument("--promotional", action="store_true", help="the text advertises something")
    p.add_argument("--json", action="store_true")
    p.add_argument("--example", action="store_true", help="print a sample with mistakes and exit")
    a = p.parse_args()
    if a.example:
        sys.stdout.write(EXAMPLE)
        return 0
    try:
        raw = open(a.file, encoding="utf-8").read() if a.file else sys.stdin.read()
    except (OSError, UnicodeDecodeError) as e:
        print(f"Cannot read the input: {e}", file=sys.stderr)
        return 2
    lines = raw.splitlines()
    if not any(re.search(rf"[{HEB}]", l) for l in lines):
        print("The input holds no Hebrew text.", file=sys.stderr)
        return 2
    out = []
    for n, line in enumerate(lines, 1):
        check_line(n, line, out)
    if a.kind == "email-subject":
        check_subject(lines[0], a.promotional, out)
    if a.kind == "email":
        check_subject(lines[0], a.promotional, out)
        check_email_body(lines[1:], a.promotional, out)
    errors = sum(f["level"] == "error" for f in out)
    if a.json:
        print(json.dumps({"errors": errors, "findings": out}, ensure_ascii=False, indent=1))
    else:
        for f in out:
            print(f'{f["level"].upper():5} line {f["line"]:>3}  {f["rule"]:<20} {f["text"]}\n      {f["fix"]}')
        print(f"\n{errors} errors, {sum(f['level'] == 'warn' for f in out)} warnings, {sum(f['level'] == 'note' for f in out)} notes")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
