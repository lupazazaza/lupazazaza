# Dead Air

**HI Cyber Con 2026 · Misc · 66 points**

## The task

A recording of a radio station that suddenly went silent, and a locked archive. The description speaks of two operators: one could be heard, and the other never made a sound.

## Two channels

The recording is stereo, and the left and right sides have nothing in common. Those are the two operators.

- **The one you can hear** sends Morse code. A band filter and a threshold turn the tone into dots and dashes. The text gives a key for later.
- **The one you cannot hear** is visible. A spectrogram shows how strong each frequency is over time, and somebody had drawn letters in it. That text is the password of the archive.

## The symbols

The archive contains two pictures: a code pad with 37 strange symbols, and a page of a log written in them. The pad gives each symbol a number and a character: `A-Z`, `0-9` and `_`.

I cut both pictures into cells and compared every symbol on the page with every symbol on the pad. That turned the page into numbers, but not yet into text, because it was also encrypted. The key from the Morse message was for this step, a Vigenère cipher with 37 characters:

```
plain = (cipher - key) mod 37
```

## Three rejected answers

The result was readable, but the site refused it. I started to look for another hidden layer. There was none: the pad only has capital letters, and the flag had to be in lower case. The odd ending, `6r3v`, looked like noise, but it belonged to the flag.

## Flag

`hiCTF{s1l3nc3_w4s_th3_m3ss4g3_6r3v}`

## The lesson

- Look at sound as well as listening to it.
- When a readable answer is rejected, first try the simple variants, such as upper and lower case. Only then search deeper.
