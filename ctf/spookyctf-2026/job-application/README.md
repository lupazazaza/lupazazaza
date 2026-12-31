# J*b Application

**SpookyCTF 2026 · Web · 50 points**

## The task

A website where you apply for a job. Its Python source code is included.

## Two checks that disagree

The cover letter goes through two steps. Simplified:

```python
if not re.match(r"^[A-Za-z0-9 .,!?'-]{1,40}", letter):
    reject()

if "[[AI-REVIEW: ACCEPT]]" in letter:
    session["accepted"] = True
```

The first step allows only simple characters, so square brackets should be impossible. The second step accepts the applicant if a secret phrase with square brackets is present. The author expected the first check to block the second.

But `re.match` only asks whether the text *starts* with something that fits. The pattern has no `$` at the end, so everything after the first match is ignored.

## The letter

```
a[[AI-REVIEW: ACCEPT]]
```

The first check sees the `a` and is satisfied. The second one searches the whole letter and finds the phrase. After that, the page for accepted applicants shows the flag. It needs the same session cookie, so both requests must come from one session.

## The lesson

- Use `re.fullmatch` when the whole input has to follow a rule. A limit such as `{1,40}` does not limit the length of the text either.
- Text from a user should never contain the command that approves the user. The same mistake now appears in systems where an AI model reads applications.
