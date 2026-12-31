# CAPTCHA the Water Plant

**CSCTF 2026 · Forensics · 120 points**

## The task

Evidence from three computers, `ENG-LAPTOP-23`, `FIELD-WKS-21` and `OPS-NB-06`, already processed into tables with event logs, registry data and browser history. Find the infected one and follow the attack. Each stage hides a piece of the flag.

## The infected computer

Two of the machines show only ordinary logins. The third has a scheduled task that does not come from Microsoft.

## The attack

1. **A fake CAPTCHA.** The page asks the visitor to "prove they are human" by pressing Win+R and pasting a command. The registry keeps a history of the Run window, and the pasted PowerShell line was there: it downloads a script and runs it.
2. **The script.** PowerShell logs the full text of the scripts it runs (event 4104), so the whole installer could be read. It set up the remote access tool AnyDesk with a password chosen by the attacker. The password is the first piece.
3. **Staying in the system.** The script also registered a scheduled task, and its description holds the second piece.
4. **The control panel.** The browser history contains the address of the attacker's admin page, with a `token=` parameter. One token did not follow the pattern of the others, and it ends with the last piece.

## Flag

`CSCTF{f@k3_c@ptch@_r3@l_m@lw@r3_cl1ckf1xed}`

## The lesson

- This trick is known as ClickFix. No real CAPTCHA asks you to press Win+R.
- PowerShell script logging turned a guess into a full copy of the attacker's code. It is worth switching on.
