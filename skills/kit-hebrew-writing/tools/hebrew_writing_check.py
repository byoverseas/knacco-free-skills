#!/usr/bin/env python3
"""Check Hebrew writing for the mistakes that Israeli readers notice.

Standard library only. Reads a UTF-8 text or Markdown file (or standard input)
and reports findings by line. Exit code 0: no errors; 1: errors found; 2: bad input.

  python3 hebrew_writing_check.py copy.txt
  python3 hebrew_writing_check.py copy.txt --kind email-subject --promotional
  python3 hebrew_writing_check.py --example > copy.txt
"""
import argparse
import json
import re
import sys

HEB = "א-ת"
NIQQUD = re.compile("[֑-ֽֿ-ׇ]")
FINAL = {"כ": "ך", "מ": "ם", "נ": "ן", "פ": "ף", "צ": "ץ"}
FINALS = "ךםןףץ"

INVISIBLE = re.compile("[\u200b\u200e\u200f\u202a-\u202e\u2066-\u2069\ufeff]")
MASC_SG = "אתר|לוגו|עיצוב|סרטון|דף|קובץ|פוסט|מוצר|קורס|מדריך|מבצע|שירות|מחיר|קוד|שלב|חודש"
FEM_SG = "תמונה|פנייה|הצעה|מערכת|חבילה|מודעה|בקשה|שיחה|פגישה|חנות|הנחה|הזמנה|הודעה|תוכנית|גרסה"
MASC = "אנשים|ימים|עיצובים|סרטונים|חודשים|דפים|שלבים|קבצים|לקוחות|עסקים|מוצרים|קורסים|מדריכים|שיעורים|שבועות|מבצעים"
FEM = "פגישות|שנים|שעות|דקות|מודעות|תמונות|בקשות|הצעות|שיחות|חבילות|הזמנות|הודעות|חנויות|הנחות|גרסאות"
NUM_M = {"שלוש": "שלושה", "ארבע": "ארבעה", "חמש": "חמישה", "שש": "שישה", "שבע": "שבעה", "תשע": "תשעה", "עשר": "עשרה"}
NUM_F = {v: k for k, v in NUM_M.items()}
# Wording that reads as translated, office-formal or empty. Each is a note: the writer decides.
PHRASES = [
    (r"על מנת", "Everyday form: כדי."),
    (r"(?<![\u05d0-\u05ea])בכדי", "Everyday form: כדי."),
    (r"(?<![\u05d0-\u05ea])(הננו|הינו|הינה|הינם)(?![\u05d0-\u05ea])", "Office-formal. Use אנחנו, or drop the word."),
    (r"אנחנו נרגשים|אנו נרגשים|שמחים להכריז|גאים להציג", "Start with the news itself."),
    (r"לחצו כאן|לחץ כאן|לחצי כאן", "Name the place the link leads to."),
    (r"למדו עוד|למד עוד", "Common form: לפרטים."),
    (r"בעולם ה[\u05d0-\u05ea]+י(?![\u05d0-\u05ea])", "Say what you do: עוסק ב…"),
    (r"פתרונות מתקדמים|מענה כולל|נוכחות דיגיטלית|מסע של", "Abstract. Say what the product or service does."),
    (r"אולר שווי?יצרי", "A stock image. Name the things you do."),
    (r"לא רק [^,.]{3,30},? אלא גם", "Check that the contrast is real."),
    (r"(?<![\u05d0-\u05ea])(תמיד|מובטח|אף פעם)(?![\u05d0-\u05ea])|100%", "An absolute promise. Say what can be checked."),
    (r"אין צורך ל", "Spoken form: לא צריך ל…"),
    (r"(?<![\u05d0-\u05ea])(סבבה|תכלס|וואלה|בקטנה)(?![\u05d0-\u05ea])", "Slang. Keep it only where the brand already speaks this way."),
]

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
            if re.search("(סאפ|צאפ)$", word):
                continue  # WhatsApp in Hebrew letters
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
                           f"A prefix letter is joined to what follows: {m.group(1)}\u05be{m.group(2)}…"))
    # 5b. The Academy of the Hebrew Language joins a prefix to a number or a Latin word with a maqaf (־).
    for m in re.finditer(rf"(?<![{HEB}])([בכלמשוה]{{1,2}})-(?=[A-Za-z0-9₪])", line):
        out.append(finding("note", n, "maqaf", m.group(0) + line[m.end(): m.end() + 6],
                           f"Standard form: {m.group(1)}\u05be… with a maqaf (־) in place of the keyboard hyphen."))
    for m in re.finditer(r"(?<![\d.,/-])\d{1,4}-\d{1,4}(?![\d/-])", line):
        if not re.match(r"0\d{1,2}-\d", m.group(0)):
            out.append(finding("note", n, "range", m.group(0), "A range takes a dash (–): " + m.group(0).replace("-", "–") + "."))
    # 5c. Number words take the opposite ending: the form in ־ה goes with masculine nouns.
    for m in re.finditer(rf"(?<![{HEB}])(שלוש|ארבע|חמש|שש|שבע|שמונה|תשע|עשר) ({MASC})(?![{HEB}])", line):
        if m.group(1) != "שמונה":
            out.append(finding("error", n, "number-gender", m.group(0), f"Masculine noun: {NUM_M[m.group(1)]} {m.group(2)}."))
    for m in re.finditer(rf"(?<![{HEB}])(שלושה|ארבעה|חמישה|שישה|שבעה|תשעה|עשרה) ({FEM})(?![{HEB}])", line):
        out.append(finding("error", n, "number-gender", m.group(0), f"Feminine noun: {NUM_F[m.group(1)]} {m.group(2)}."))
    for m in re.finditer(rf"(?<![{HEB}])שני ({FEM})(?![{HEB}])|(?<![{HEB}])שתי ({MASC})(?![{HEB}])", line):
        out.append(finding("error", n, "number-gender", m.group(0), "שני with a masculine noun, שתי with a feminine noun."))
    for m in re.finditer(rf"(?<![{HEB}])מ?יומיים עבודה", line):
        out.append(finding("error", n, "two-days", m.group(0), "Write שני ימי עבודה."))
    # 5d. Adjective and noun agree in gender.
    for m in re.finditer(rf"(?<![{HEB}])({FEM_SG}) (חדש|מוכן|קצר|ראשון|גדול|נוסף|קטן|מיוחד)(?![{HEB}])", line):
        out.append(finding("warn", n, "agreement", m.group(0), "Feminine noun with a masculine adjective."))
    for m in re.finditer(rf"(?<![{HEB}])({MASC_SG}) (חדשה|מוכנה|קצרה|ראשונה|גדולה|נוספת|קטנה|מיוחדת)(?![{HEB}])", line):
        out.append(finding("warn", n, "agreement", m.group(0), "Masculine noun with a feminine adjective."))
    # 5e. Other marks of a text that is not ready.
    for m in re.finditer(r"\[[^\]\n]{1,40}\](?!\()|_{3,}|\bTODO\b|\bXXX\b", line):
        out.append(finding("error", n, "placeholder", m.group(0), "A placeholder is left in the text."))
    if INVISIBLE.search(line):
        out.append(finding("error", n, "invisible-mark", "", "The line holds an invisible direction or zero-width character. Remove it."))
    for m in re.finditer(rf"[{HEB}]+/[הת](?![{HEB}])|[{HEB}]+/ות(?![{HEB}])", line):
        out.append(finding("warn", n, "slash-form", m.group(0), "Rephrase without the slash, for example with כל מי ש־."))
    for m in re.finditer(r"בערך כ[־-]|עד [^.,]{0,25}בערך", line):
        out.append(finding("warn", n, "two-approximations", m.group(0), "One word of approximation is enough."))
    for m in re.finditer(r'בלי מע["״]מ', line):
        out.append(finding("warn", n, "vat-wording", m.group(0), "Say which: לא כולל מע״מ, or המחיר סופי."))
    for sentence in re.split(r"[.!?]", re.sub(r"\d{1,2}:\d{2}|https?:\S+|פרסומת:", "", line)):
        if sentence.count(":") > 1:
            out.append(finding("warn", n, "two-colons", sentence.strip()[:40], "Two colons in one sentence. Split it."))
    for phrase, fix in PHRASES:
        for m in re.finditer(phrase, line):
            out.append(finding("note", n, "wording", m.group(0), fix))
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


def check_text(lines, author, out):
    text = "\n".join(lines)
    last = len(lines)
    if re.search(rf"(?<![{HEB}])הכל(?![{HEB}])", text):
        out.append(finding("note", last, "full-spelling", "הכל", "Standard full spelling when the word stands alone: הכול."))
    forms = set(re.findall(r"וואטסאפ|ווטסאפ|ואטסאפ|וואצאפ|ווצאפ|וטסאפ|WhatsApp", text))
    if len(forms) > 1:
        out.append(finding("warn", last, "one-spelling", " / ".join(sorted(forms)), "One spelling of the name through the whole text."))
    singular = re.search(rf"(?<![{HEB}])(אתה|שלך|אליך|תגיד|תגידי|כתוב לי|כתבי לי)(?![{HEB}])", text)
    plural = re.search(rf"(?<![{HEB}])(אתם|שלכם|אליכם|תגידו|כתבו לי|לכם)(?![{HEB}])", text)
    if singular and plural:
        out.append(finding("warn", last, "mixed-address", f"{singular.group(0)} / {plural.group(0)}",
                           "The text speaks to one reader and to several. Choose one form of address."))
    if len({s.replace(" ", "") for s in re.findall(r"\d ?₪|₪ ?\d", re.sub(r"\d", "0", text))}) > 1:
        out.append(finding("warn", last, "shekel-form", "", "The shekel sign sits in more than one position. Choose one form."))
    if author and re.search(rf"(?<![{HEB}])אני(?![{HEB}])", text):
        for n, line in enumerate(lines, 1):
            if re.match(rf"\s*{re.escape(author)}\s+[{HEB}]", line):
                out.append(finding("warn", n, "third-person", line.strip()[:30],
                                   "The text speaks as אני and also about its author by name. Keep the first person."))
    run = 0
    for n, line in enumerate(lines, 1):
        for sentence in re.findall(r"[^.!?\n]+[.]", line):
            words = len(sentence.split())
            run = run + 1 if 0 < words <= 4 else 0
            if run == 4:
                out.append(finding("note", n, "choppy", "", "Four very short sentences in a row. Join some with ו, אבל, כדי ש."))


def check_subject(subject, promotional, out):
    if promotional and not subject.lstrip().startswith("פרסומת"):
        out.append(finding("error", 1, "ad-label", subject[:40],
                           "A promotional email subject in Israel starts with the word פרסומת. See references/israeli-email-rules.md."))
    if subject.count(":") > 1:
        out.append(finding("warn", 1, "two-colons", subject[:40], "Two colons in one subject. Use a dash after the label's colon."))
    if len(subject) > 60:
        out.append(finding("note", 1, "subject-length", str(len(subject)), "Over 60 characters. Phones cut the end."))


def check_email_body(lines, promotional, out):
    """The three details section 30A(e) asks an advertising email to show. Form only, not legal advice."""
    if not promotional:
        return
    text = "\n".join(lines)
    last = len(lines) + 1
    if not re.search(r"הסר|להסיר|ביטול הרשמה|לבטל את ההרשמה|הודעת סירוב|unsubscribe", text, re.I):
        out.append(finding("error", last, "refusal", "",
                           "The email names no way to refuse further messages."))
    elif not re.search(r"https?://|www\.|@", text):
        out.append(finding("warn", last, "refusal-address", "",
                           "Give a working web or email address for the refusal notice."))
    if not re.search(r"@|\d{2,3}-\d{3}-?\d{4}|https?://", text):
        out.append(finding("warn", last, "sender-details", "",
                           "Show the sender's name, address and a way to reach them."))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file", nargs="?", help="UTF-8 text file; standard input when omitted")
    p.add_argument("--kind", choices=["text", "email", "email-subject"], default="text")
    p.add_argument("--promotional", action="store_true", help="the text advertises something")
    p.add_argument("--author", help="the author's first name, to catch a first-person text that also speaks about its author")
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
    check_text(lines, a.author, out)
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
