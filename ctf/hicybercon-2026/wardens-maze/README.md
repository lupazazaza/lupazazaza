# Warden's Maze

**HI Cyber Con 2026 · Misc · 58 points**

## The task

A small Pac-Man-like game that runs over a network connection. In the middle of the maze is a vault, closed with walls on every side. No key and no door exist, and the rules of movement are implemented correctly. The mistake is somewhere else in the game, and we get the program to look for it.

## Reading a program without names

The game is written in Rust, and all function names were removed. Rust leaves something else behind: for every place where the program could stop with an error, it stores the source file, line and column. That gives a map of all places where the code reads or writes an array.

One function calculated the position of a cell in two ways. The normal one is `y * width + x`. The other, in the code that decides what the player can see, was a hand-made shortcut. If the two ever disagree, a value meant for one cell is written into another.

## Letting the game show the bug

I did not calculate by hand when that happens. A script walked to every reachable cell and compared the maze with the original after each step. In one position, a wall several cells away turned into floor, and it stayed that way.

From there it was only a matter of walking: go to that position, then through the opening into the vault. The service creates a new token for each instance, so the final run had to be on the live server.

## Flag

`hiCTF{maze-warden-vault-seed-2026_2f09f6e330}`

## The lesson

- The same calculation in two places will sooner or later give two results.
- A comparison after every step finds quiet errors that never crash the program.
