# SignXML: expensive work before the signature is checked

**Advisory:** [GHSA-62hr-cmmj-jhv2](https://github.com/XML-Security/signxml/security/advisories/GHSA-62hr-cmmj-jhv2) · Moderate
**Affected:** 5.6.1 and earlier. **Fixed in** 5.6.2.
**Credit:** lupazazaza (reporter)

## The bug

SignXML is a Python library that creates and verifies XML signatures. To verify one, it first has to validate the signature against a schema and bring the signed part into a canonical form. Only then can it check whether the signature is genuine.

Both steps ran on content chosen by the sender, and their cost grew much faster than the size of the document:

| Step | Growth |
|---|---|
| Inclusive canonicalization, CPU | elements × namespaces², so a document twice as large takes about eight times longer |
| Schema validation and exclusive canonicalization, memory | with the square of the document size |

The published advisory also covers slow handling of very long certificate and key values.

## Why it mattered

The sender needed no key, account or valid signature. A document of a few dozen kilobytes was enough, and pinning the trusted certificate did not help, because the work was done before the certificate mattered.

Measured on my machine:

| Unsigned document | 5.6.1 | 5.6.2 |
|---|---|---|
| CPU case, 19 KB | 2.2 s | 0.01 s, rejected |
| Memory case, 59 KB | +290 MB | +1 MB, rejected |
| Valid signed document, 2 KB (control) | accepted | accepted |

This is a denial of service only. It does not let anyone forge a signature or read data.

## How it was found

Earlier passes over the code looked for ways to forge a signature. This one asked a different question: what does the library do with a document *before* it knows who sent it, and how does the cost grow? I used AI-assisted code review (Claude), then measured growing documents next to harmless ones of similar size.

## The fix

Version 5.6.2 checks limits on namespaces, name lengths and the number of nodes before the expensive steps, so oversized input is rejected early.

## The lesson

- Everything that runs before the signature check is open to anyone, even if the result is thrown away.
- A request size limit is not enough when cost grows with the square or cube of the size.
- Measure at least three sizes. One slow document may be bad luck; the growth between sizes shows the problem.

## Timeline

- 2026-12-29: reported privately through GitHub
- 2026-12-30: fixed version 5.6.2 released
- 2026-12-31: advisory published
