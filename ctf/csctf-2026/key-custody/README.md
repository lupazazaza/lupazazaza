# Key Custody

**CSCTF 2026 · Web · 120 points** · script: [forge.py](forge.py)

## The service

The service gives every visitor a signed token (JWT) with the role of an ordinary user. An admin page needs `role: admin`. The service's own description says that the signing key is chosen by the token's `kid` field.

## The idea

`kid` means "key ID". It is part of the token, so the visitor controls it, and it is read *before* the signature is checked. If the server uses it as a file name, the visitor can choose which file is the key. Then all that is needed is a file whose content the visitor knows.

The service also has a `/public/<name>` route for logos and similar files.

## Finding a known file

The route does not list its files, but its errors differ:

- `not found`: no such route;
- `no such asset`: the route works, there is just no file with that name.

That made guessing cheap. I tried a few hundred names built from common words and from words on the site itself, and one of them existed. The route itself was safe: `../` did not work there.

## Forging the token

1. Download the public file. Its exact bytes become the key.
2. Take the claims from my own token and change the role to `admin`.
3. Set `kid` to a path that leads to the same file, such as `../public/<name>`.
4. Sign with HMAC-SHA256.

The code that loads keys did not check the path, although the public route did. The server read the public file as its secret key, and the signature matched.

## The lesson

- Everything in a token is untrusted until the signature has been checked, including the field that says how to check it.
- Look up keys in a fixed list. Never build a file path from `kid`.
