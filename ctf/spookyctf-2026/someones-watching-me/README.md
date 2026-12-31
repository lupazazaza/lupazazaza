# I Feel Like Someone's Watching Me

**SpookyCTF 2026 · Crypto · 50 points** · script: [solve.py](solve.py)

## The task

A letter left at a gravestone. The letters are scrambled, but spaces, punctuation and capitals are still in place.

## Choosing the method

When the shape of the words survives, every letter was probably replaced by another one, always the same. There are about 4 × 10^26 such alphabets, so trying them all is impossible. Short words make it easy anyway.

## Finding the first letters

- A word of one letter is `I` or `a`.
- `D'mp` has an apostrophe before two letters. `I've` fits.
- `fcp` is short and appears often, which suggests `the`.

The last two guesses support each other: both say that `p` stands for `e`. The greeting at the start, "Dearest", and the signature gave more letters, and the rest followed from half-readable words.

The script takes such pairs and applies them. It also checks that no two letters stand for the same one, which catches a wrong guess at once:

```bash
python3 solve.py letter.txt "D'mp=I've" "fcp=the"
```

## A trap

One word came out as `eyez`. It looks like a mistake in the table, but changing it would break other words. The author wrote it that way on purpose.

The decoded letter explains the rest: take its phrase, replace spaces with underscores and put it into the usual flag format.

## The lesson

Trust the structure more than the dictionary. If a table works for the whole text, one strange word is probably the author's.
