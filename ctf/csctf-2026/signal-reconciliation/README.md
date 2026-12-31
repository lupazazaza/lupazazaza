# Signal Reconciliation

**CSCTF 2026 · Forensics · 120 points**

## The task

An archive with a flight log (`flight.ndjson`), a mission note, a list of checksums and a written procedure. The procedure explains every step: integrate the readings, compare them with the reported values, mark the time windows that break a rule, write a report in an exact format and hash it. The flag is the start of that hash.

Nothing is hidden. The difficulty is doing exactly what the document says.

## What mattered

- **Whole numbers only.** The procedure is defined on integers, so there is no place for floating point. I also counted the divisions that were not exact, because languages round negative numbers differently.
- **The complete list.** The report needs every window that meets the condition, not just the first one. There were 18.
- **Exact text.** The number of lines, the final line break and the way numbers are written all change the hash.
- **The test case first.** The procedure includes an example with a known hash. I did not touch the real data until my code reproduced it.

The decision for this flight was `QUARANTINE_GNSS_PROFILE`: do not trust the satellite positioning data. The report was 26,478 bytes long. The flag is the first 25 bytes of its SHA-256, in Base32 without padding.

## Flag

`CSCTF{EOSL5C6VZ54TN2PWXUO2B5TVHMVY5G3NWPILLYY}`

## The lesson

If a specification comes with a known answer, use it before anything else. A hash gives no hint about how close you are: a missing line break looks as wrong as a missing chapter.
