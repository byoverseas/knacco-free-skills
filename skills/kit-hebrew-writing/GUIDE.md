# Hebrew Writing: the guide

Four steps. The first three are writing. The fourth is a check that runs on your machine.

## Step 1. Fix the reader and the place

Write one line before any copy: who reads it, where, and what they should do next.

> בעלת חנות אונליין קטנה, קוראת בפיד של לינקדאין, נכנסת לעמוד המבצע.

Address the reader in the plural (אתם, שלכם) unless the brand already speaks in the singular. The plural reads as neutral and avoids choosing a gender.

## Step 2. Write it as Hebrew

- Every sentence names something the reader can picture.
- One speaker: a text in your own name says אני or אנחנו throughout.
- Short sentences. One idea in each.
- Start with the verb or the benefit, not with the brand.
- Everyday words: "קונים פעם אחת" and not "מבצעים רכישה חד-פעמית".
- No chain of nouns joined by של. Split the sentence.
- English terms the reader uses daily stay in English (AI, PDF, WhatsApp). Others get a Hebrew word.

| Translated | Hebrew |
|---|---|
| אנחנו נרגשים להכריז על ההשקה של המוצר החדש שלנו | המוצר החדש כאן |
| לחצו כאן על מנת ללמוד עוד | לפרטים |
| זה הולך לחסוך לכם זמן | תחסכו זמן |

More pairs are in `references/translated-hebrew.md`.

## Step 3. Set the formats

Choose once, then keep to it through the text (`references/israeli-formats.md`):

- A prefix before a number or a Latin word takes a maqaf: ב־27, ל־PDF.
- Price: ₪249 or 249 ש״ח. Say whether it includes VAT (כולל מע״מ) when you sell to businesses.
- Date: 27 בנובמבר, or 27.11.2026. Day first, always.
- Number words: שלושה קורסים, שלוש חבילות.
- Hours: 09:00 to 17:00, on a 24-hour clock.
- Phone: 050-123-4567; from abroad +972-50-123-4567.
- A discount on everything: "40% הנחה על כל החנות".

## Step 4. Run the check

```sh
python3 tools/hebrew_writing_check.py copy.txt
python3 tools/hebrew_writing_check.py email.txt --kind email --promotional
```

For an email, the first line of the file is the subject.

| Level | Meaning | What to do |
|---|---|---|
| ERROR | A mistake a reader sees at once | Fix it, or answer it in one line |
| WARN | A form that should be consistent | Fix it unless the brand has its own rule |
| NOTE | Worth a look | Judge it |

What the tool looks for:

- **Letters and marks:** a regular letter where a final letter belongs (משתלמ → משתלם), straight quote marks in abbreviations (ש"ח → ש״ח), a prefix cut off from a number or a Latin word (ב 31 → ב־31), a keyboard hyphen where a maqaf belongs, a hyphen in a range, invisible direction marks.
- **Agreement:** number words with the wrong ending (שלוש אנשים → שלושה אנשים), an adjective in the wrong gender (מערכת חדש), "יומיים עבודה".
- **Speaker and reader:** singular and plural address in one text, slash forms (לקוח/ה), and with `--author` a first-person text that also speaks about its author by name.
- **Wording:** office-formal words (על מנת, הננו), translated openings (אנחנו נרגשים להכריז), "לחצו כאן", abstract filler, absolute promises, slang, four very short sentences in a row.
- **Prices and numbers:** a space after ₪, ₪ and ש״ח together, "בלי מע״מ", two words of approximation, an Israeli phone number written as one block.
- **Not ready:** placeholders such as [קישור], blank lines to fill and TODO.
- **Direction:** a line that starts with a Latin word.
- **Promotional email:** the word פרסומת at the start of the subject, a way to refuse with an address, and the sender's details.

A word that ends in פ gets a note, not an error, because borrowed words and names keep it (קליפ, פיליפ). Wording findings are notes: the tool points, the writer decides.

## Review order

1. Read the text aloud once. Anything you would not say, rewrite.
2. Run the check and clear the errors.
3. Paste the text where it will appear and look at it on a phone: line direction, numbers and prices.
