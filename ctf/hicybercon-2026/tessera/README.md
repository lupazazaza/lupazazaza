# TESSERA

**HI Cyber Con 2026 · Forensics · 64 points**

## The task

An archive and a description written like a poem: whispers through an unmapped door, a sightless room, a phantom that redirects reality. The flag has three parts, and the poem has three images.

It sounds like network traffic. In fact the archive holds system files from a Windows 11 virtual machine: the file table, the registry and event logs.

## The log that was not empty

The best evidence was in the PowerShell log. My parser reported 0 events, which looked like an empty log. But the file was large. Searching its raw bytes for text in UTF-16, the encoding Windows uses, showed that it was full.

PowerShell records the scripts it runs, and one of them was the author's own script that had prepared the challenge. It showed how the parts were hidden, so the poem started to make sense.

## Three hiding places

| Image | Meaning | Where the part was |
|---|---|---|
| an unmapped door | ALPC ports, which Windows programs use to talk to each other | in an event trace file, as hex text XORed with `0x5A` |
| a sightless room | Session 0, where services run without a screen | in the profile of the system account, protected with DPAPI, which ties data to one computer |
| a phantom that redirects | reparse points, the mechanism behind links in NTFS | inside the data of a reparse point with an unusual type |

I checked every part against the real files. The script only shows what the author planned, not what ended up in the archive.

## Flag

`hiCTF{alpc_p0rt_c0lloquy_s35s10n_z3r0_syst3npr0f1l3_r3p4r53_buff3r_vort3x}`

## The lesson

- "0 events" from a tool may mean "I could not read this". Compare it with the size of the file.
- Logs also record the person who prepared the evidence.
