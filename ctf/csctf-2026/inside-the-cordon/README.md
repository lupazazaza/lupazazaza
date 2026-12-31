# Inside the Cordon

**CSCTF 2026 · Web · 270 points**

## The service

A site with a PIN and a closed room. You enter the PIN, activate your session, and the page then sends your position over a WebSocket. Only people inside the area may enter the room.

Everything important was in the page's own JavaScript.

## The PIN that did not matter

Activation takes two requests:

1. `check` receives the PIN and returns `success` and an `attempt` number;
2. `activate` receives the `attempt` number and returns access.

The *browser* looks at `success` and decides whether to send the second request. The server never asks. I sent a wrong PIN, took the `attempt` number from the refusal and called `activate` myself. It worked.

## Standing in the right place

The page always reports the same position, outside the area. The server can only believe what it is told, so I sent the coordinates of the centre. It answered that I was eligible, for a short time.

## The message nobody mentioned

The page has no code for entering the room, so the name of that message had to be guessed. The error codes helped: an unknown type gives `BAD_MESSAGE`, while a real one sent too early gives `NOT_ELIGIBLE`. A few guesses in the style of the other messages were enough.

Eligibility expires quickly, so the last step was a small script that sends the position and the entry request one right after the other. The server answered with the room's data, including the flag.

## The lesson

- A check in the browser is a hint for honest users, not protection. The server has to repeat it.
- Position, time and device details sent by the client are claims, not facts.
- Different error messages tell an outsider which guesses are close.
