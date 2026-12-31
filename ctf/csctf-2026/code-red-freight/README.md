# Code Red Freight

**CSCTF 2026 · Forensics · 270 points** · script: [triage.py](triage.py)

## The task

Exported logs from a company's Microsoft 365, plus two pictures: a phishing e-mail and the page it leads to. The flag has three parts: the attacker's device, the mail rule that leaked messages, and the number of files they downloaded.

## The trick in the e-mail

The e-mail offers a shared file and asks the reader to enter a code at `microsoft.com/devicelogin`. That page is real. It exists for devices without a keyboard, such as TVs: you type the code on your phone, and the TV is signed in. Here the code belonged to the attacker, so the victim signed the *attacker* in. No password was stolen and no fake page was needed.

## Following the session

1. **The address.** Sign-in logs record the method. Only one sign-in used `deviceCodeFlow`, and it came from `203.0.113.77`, an address the victim never used.
2. **The device.** Soon after, the same address registered a device named `D3VC0DE-R3L4Y`, which gives the attacker lasting access. The victim had registered a laptop the day before from the usual address, so that one is not suspicious.
3. **The rule.** The same address created an inbox rule, `M4N1F3ST-L3AK`, that forwards mail to an outside mailbox. The victim's own rule, which only sorts newsletters, is a decoy.
4. **The files.** Counting only `FileDownloaded` events from that address gives 4. Opening or previewing a file is a different event and does not count.

## Flag

`CSCTF{D3VC0DE-R3L4Y_M4N1F3ST-L3AK_4}`

## The lesson

- Checking the address bar does not help here, because the site is genuine. Never enter a code that somebody sent you.
- Companies that do not need device code sign-in can block it with a policy.
