# Vladyslav (lupazazaza)

I look for vulnerabilities in open-source software and report them privately to the maintainers. My focus is access control, authentication and token handling. Based in Ukraine.

## Published advisories

| Project | Issue | Severity | Advisory |
|---|---|---|---|
| [SignXML](https://github.com/XML-Security/signxml) | Small unsigned documents exhaust CPU or memory before the signature is checked | Moderate | [GHSA-62hr-cmmj-jhv2](https://github.com/XML-Security/signxml/security/advisories/GHSA-62hr-cmmj-jhv2) · [write-up](writeups/signxml-work-before-signature.md) |
| [TimeTracker](https://github.com/DRYTRIX/TimeTracker) | Moving a time entry to another project skips the access check (CWE-639, CWE-863) | Moderate, 5.4 | [GHSA-9h49-q9gg-6vmm](https://github.com/DRYTRIX/TimeTracker/security/advisories/GHSA-9h49-q9gg-6vmm) · [write-up](writeups/timetracker-access-check.md) |

I add reports here only after the maintainers publish them.

## How I work

- I test only on my own machine, or where a program's rules allow it.
- Findings are reproduced locally before I report them, with control cases that should fail.
- Reports go through the project's private channel and include a proof of concept and, where I can, a suggested fix.
- I use AI-assisted code review (Claude) and say so in my reports.

## Also

- CTF: web, crypto, forensics and reverse engineering. [Write-ups](ctf/README.md)
- [web-ci](https://github.com/lupazazaza/web-ci): a CI/CD study project
