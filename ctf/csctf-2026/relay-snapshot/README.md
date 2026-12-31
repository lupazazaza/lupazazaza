# Operation Dawn: Relay Snapshot

**CSCTF 2026 · Forensics · 120 points** · script: [walk_heap.py](walk_heap.py)

## The task

`relay.core` is a memory dump of a small Linux program. The flag was in its memory, but not in one piece.

## What strings shows

Searching for text finds `CSCTF` on its own, next to scraps such as `{20_`, `_mov`, `e_orc` and `59c}`, and some words that do not belong: `burn_it`, `fall_back`, `relieve_`. The pieces are there, but nothing says in which order to read them.

## Following the pointers

The scraps sit in heap blocks of the same size, `0x31` in the allocator's header. Each block looks like this:

| Offset | Content |
|---|---|
| 0 | address of the next block |
| 8 | length of the text |
| 12 | the text |

That is a linked list. The memory map in the dump turns each address into a place in the file, so the script can start from a block nobody points to and follow the links. One chain has eleven blocks and starts with `CSCTF`. The other words are single blocks with no links: decoys.

The stack confirmed the order. It still held an array with the addresses of the same blocks, in the same sequence.

## Flag

`CSCTF{20_dock_move_orchard_elm_grove_dusk_86659c}`

## The lesson

Text search finds data but loses structure. When the order matters, read memory the way the program did, through its pointers.
