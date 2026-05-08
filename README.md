# ContentVerify

ContentVerify is a GenLayer intelligent contract for reviewing online content against natural-language verification rules.

## What it does

ContentVerify takes:
- a content URL
- verification rules
- a short submission note

It then:
- fetches the page using live web data
- evaluates the content against the provided rules
- returns:
  - approved or rejected
  - score from 0 to 10
  - short reason

## Why this fits GenLayer

This project is a GenLayer-native content verification use case.

It combines:
- live web data
- AI evaluation
- validator consensus

This makes it suitable for checking whether a content submission appears real, relevant, and aligned with the requested topic or standards.

## Contract methods

### Write method
- `verify_content()`

### View method
- `get_verification_data()`

## Example test used

Content URL:
`https://github.com/labiletosky/bountyjudge`

Verification rules:
`Content must be real, relevant, clearly written, and meaningfully aligned with the requested topic.`

Submission note:
`Submission includes the content page for verification.`

## Example result

- approved: true
- score: 8
- reason: The content page is real, relevant, and aligned with the requested topic.

## Files

- `contentVerify.py` — main GenLayer contract
- `README.md` — project overview