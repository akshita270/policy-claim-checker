# Policy Claim Checker

A tiny Python tool that checks each sentence in an AI answer against a reference policy. It uses deterministic word overlap, so it needs no API key, model, or third-party package.

## Run it

Requires Python 3.10+.

```bash
python checker.py --reference-file policy.txt --answer-file answer.txt --pretty
```

Or pass text directly:

```bash
python checker.py --reference "Returns are allowed within 30 days." --answer "Returns are allowed within 30 days."
```

Output is JSON. Each claim includes a verdict, a score, the closest reference sentence, and a short explanation.

## Example cases

```bash
python examples.py
```

The examples cover:

- **Supported:** the answer repeats a return-window rule from the policy.
- **Unsupported:** the answer invents a 90-day window and a refund promise.
- **Uncertain:** the answer combines a supported return window with an unsupported instant-refund promise.

## Tests

```bash
python -m unittest discover -s tests -v
```

## How it works

1. Split the reference and answer into sentence-like pieces.
2. Remove common filler words and compare the remaining unique words.
3. Score each answer claim against every reference sentence using the share of claim words found in the best match.
4. Return `supported` at 0.72 or higher, `uncertain` from 0.42 to 0.71, and `unsupported` below 0.42.

## Limits and next improvement

This is a simple baseline, not a true meaning checker. It can miss paraphrases ("within a month" vs "within 30 days") and can give a high score to a sentence that reuses policy words but changes their meaning (especially negation, numbers, or who is eligible). It also does not detect missing facts. The next change I'd make is to add explicit checks for numbers, dates, negation, and named conditions before treating a claim as supported.
