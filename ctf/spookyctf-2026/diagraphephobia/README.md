# Diagraphephobia

**SpookyCTF 2026 · Crypto · 75 points** · script: [decrypt.py](decrypt.py)

## The task

A PDF document in which the important lines are covered with black boxes.

## Under the boxes

A black box in a PDF is only a shape drawn on top. The text below it is still in the file, and `pdftotext` prints it. It was Base64, and decoding it gave 160 bytes with no visible structure. 160 is exactly ten blocks of 16 bytes, which suggests AES.

## The mode

The document also contains a picture that looks like noise, but its bytes are not random: the same 16-byte blocks repeat again and again. That is typical of ECB mode, where equal input always gives equal output. A large area of one colour remains visible as a pattern.

## The key

An AES-128 key has 16 bytes, so I looked for a text of that length. The document's properties have one in the "Subject" field:

```
lojmIt yIpoSmoH!
```

This is Klingon, roughly "open the door!". It was the key. The decrypted text was in Klingon too, with the flag in the middle.

## The lesson

- To hide text in a PDF, delete it. Real redaction tools remove the content, while a black rectangle only covers it.
- Check a document's properties before sharing it.
- ECB mode shows patterns. It should not be used for anything longer than one block.
