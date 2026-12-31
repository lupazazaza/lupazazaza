# Briefing for One

**CSCTF 2026 · Forensics · 270 points**

## The task

A Windows shortcut (`briefing.lnk`), a network capture, a small piece of a computer's registry and a short guide. The shortcut downloads an encrypted archive that opens on one particular computer only.

I never ran the shortcut. Everything can be read from the files.

## Reading the shortcut

A `.lnk` file can hold a whole command line. This one contains a PowerShell script that shows every step:

1. read `MachineGuid`, the ID Windows gives to each installation;
2. calculate the archive's password from it;
3. fetch the archive from a network folder over WebDAV;
4. check its SHA-256 and unpack it.

The password ties the archive to one computer:

```python
hmac.new(key, label + b"\x00" + machine_guid.lower().encode(), hashlib.sha256).hexdigest()
```

The key and the label are in the script, and the missing ID is in the registry file. The guide includes an example with a known result, so I checked my calculation on that first.

## Getting the archive

The capture contains the download. I joined the TCP packets, removed the HTTP headers and cut the body to the length the server had announced. The SHA-256 from the shortcut confirmed that every byte was in place. Two things are easy to get wrong here: WebDAV also sends XML answers for the same path, and leaving the headers in changes the hash.

The password opened the archive. The flag was a token in a JSON file inside.

## The lesson

- Shortcuts are programs. Windows hides the `.lnk` ending even when file extensions are shown.
- Tying a file to one computer stops sandboxes, but not someone who has that computer's registry.
- Checking a hash after every step shows at once which step went wrong.
