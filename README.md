# Simple prompt caching demo

Asks three questions about a shop handbook. The handbook is cached by the Claude
API, so only the first request pays for it in full.

```
pip install -r requirements.txt
copy .env.example .env      # then put your API key in .env
python main.py
```

## What to look for

Each answer is followed by its input token counts:

- First question: the handbook is **written to cache** (costs 1.25x).
- Next questions: the handbook is **read from cache** (costs 0.1x).

The cache lasts 5 minutes and each use restarts the timer, so a second run soon
after the first reads from cache on every question.

## Expected output

Input tokens from a real first run with `claude-haiku-5-5`, with nothing cached yet:

| Question | New | Written | Read | Billed as |
| --- | --- | --- | --- | --- |
| 1 | 23 | **1958** (stores the handbook) | 0 | about 2,470 tokens |
| 2 | 14 | 0 | **1958** (reuses it) | about 210 tokens |
| 3 | 16 | 0 | **1958** | about 212 tokens |

- **New:** the part that changes, the question. Billed at the normal price.
- **Written:** text put into the cache. Costs 1.25x, once.
- **Read:** text taken from the cache. Costs 0.1x.

```
Input cost without caching: 5927 tokens at full price
Input cost with caching:    2892 tokens at full price
Saved on input: 51%
```

"0 written" on questions 2 and 3 means caching is working. A second run within
5 minutes also reads on question 1, and saves about 89%. The counts change if you
edit the handbook or the questions.

## Things that stop it working

- Any change to the cached text, even one character, means a new cache write.
- Text that is too short is not cached, and no error is shown. The minimum for
  this model is 512 tokens.
- The demo uses `claude-haiku-5-5`, with no fallback to another model.
