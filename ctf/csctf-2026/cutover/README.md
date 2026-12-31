# Cutover

**CSCTF 2026 · Web · 540 points** · model of both bugs: [demo.js](demo.js)

## The service

A payment system in two layers. The source of the inner part, the engine, is published for audit. In front of it stands a gateway that is only described briefly. The goal is to find a hostile payment and recall it, but recalling needs the supervisor role and the engine only gives out the operator role. There is also a limit on amounts.

I compared the published engine with the live one, file by file. Only names had changed, so the interesting part had to be the way the two layers work together.

## Bug 1: the same number, read twice

The gateway checks the amount, and the engine parses it again. They do not agree on what a number looks like:

| Written as | Gateway | Engine |
|---|---|---|
| `36700000` | rejected, over the limit | 36700000 |
| `3.67e7` | "cannot tell", passed on | 36700000 |

All forms are valid JSON. The service's own documentation says that undecided cases are left to the next layer.

## Bug 2: a reference that goes too far

This does nothing for the role. The second bug is in the format used for uploads: a flat list, in which a string can point to another element by its number. The parser does roughly this:

```js
nodes[value]
```

With `"2"` that is an element. With `"__proto__"` it is `Array.prototype`, the object that *every* array in the program inherits from. The next step copies my fields into it.

The engine stores permissions in an array, used as a dictionary: `grants["RECALL"]`. After the upload every array answers `true` to that question, for every user. The upload itself was refused as invalid, but only after the damage was done.

Together, the two bugs let an operator send a recall for the hostile payment. The request also needs an unlock value, but the published source shows how to calculate it.

## The lesson

- When two components read the same data, they need the same parser. If the first one is unsure, it should refuse.
- Validate input before processing it, not after.
- Use `Map` or `Object.create(null)` for lookups by name, never an array or a plain object.
