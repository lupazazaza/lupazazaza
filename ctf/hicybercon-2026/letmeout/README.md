# LetMeOut

**HI Cyber Con 2026 · Pwn · 60 points** · model of the bug: [demo.py](demo.py)

## The task

A calculator that runs Jinja2 templates: `{{ 1+1 }}` prints 2. The source is included. The template runs in Jinja2's sandbox, all built-in functions and filters are removed, and only two small filters written by the author remain. On top of that the input has a length limit and may contain only three different letters.

## Checked as one thing, used as another

In Python everything leads to everything: from any value you can reach its class, and from there the functions that open files. These names start with an underscore, so the sandbox refuses any name that begins with `_`.

One of the author's filters returns a special kind of text. When Python converts it with `str()`, unusual characters are replaced by ordinary ones. The sandbox checks the name *before* that conversion and uses it *after*:

| Step | First character |
|---|---|
| check | `＿`, a wide Japanese-style underscore, so the name is allowed |
| use | `_`, so the name works |

## Three letters

Forbidden letters can be made from numbers, and `"%c" % 95` needs only the letter `c`. The filter's name has to fit too. The server gives its filters random names for each connection, so I reconnected until the right one was called `cuff`. Then `c`, `u` and `f` were enough for everything.

## Too long

Opening a file, reading it and spelling its name took about 210 characters, more than allowed. The way out was to stop using the calculator:

```python
breakpoint()
```

This starts Python's debugger, which reads its next commands directly from the connection, without any limits. That fits into about 170 characters, and the next line can be ordinary Python that lists the folder and prints the flag.

## The lesson

- Convert input to its normal form first and check it afterwards. The other order is a bug.
- A list of forbidden things is only as good as the author's imagination. Code from strangers belongs in a separate process with nothing worth stealing.
