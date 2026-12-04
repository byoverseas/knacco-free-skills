# Promotional email to readers in Israel

This note summarises section 30A of Israel's Communications Law (Bezeq and Broadcasts), 1982, known as the "spam law". It was read from the published text of the law in December 2026. It is a working summary, not legal advice, and the law may change. Ask a lawyer before a campaign that matters.

## Consent comes first

An advertiser may send an advertising message by email, text message, fax or automatic dialler only to a person who gave explicit consent in advance, in writing; an electronic message or a recorded call counts (subsection (b)).

One exception covers existing customers (subsection (c)). All three conditions must hold:

1. The person gave their details during a purchase, or during talks about one, and was told the details would be used for advertising messages.
2. The person was given the chance to refuse and did not.
3. The message is about a product or service similar to the one bought.

## What the message must show (subsection (e))

Clearly and prominently, in a way that does not mislead:

1. **That it is an advertisement.** The word פרסומת appears at the start of the message; in an email, in the subject line.
2. **The advertiser's name, address and contact details.**
3. **The right to send a refusal notice at any time**, with a simple and reasonable way to send it; in an email, a valid internet address of the advertiser for that purpose.

A text message shows only the advertiser's name and the contact details for a refusal.

## Refusal

A reader may refuse at any time, in writing or by the channel the message came through, at no charge beyond the cost of sending (subsection (d)). Act on a refusal at once.

## Why it matters

A court may award up to 1,000 shekels for each message sent knowingly against the section, without proof of damage (subsection (j)). Fines apply as well.

## Subject lines

- "פרסומת: 40% הנחה על כל החנות". Keep the label and one colon; use a dash for any later break.
- About 60 characters, so phones show all of it.

## What the tool checks

`hebrew_writing_check.py --kind email --promotional` checks the form only: the label in the subject, a named way to refuse with an address, and a sender detail. It cannot know whether the reader consented.

## Source

The text of the law: he.wikisource.org/wiki/חוק_התקשורת_(בזק_ושידורים), section 30א.
