# C3 Vault

**HI Cyber Con 2026 · Hardware · 60 points**

## The task

A gateway with an ESP32-C3 chip was retired, but it still has access to a remote vault. A lab saved its flash memory and its eFuses. Recover its secrets and convince the live service that we are the gateway.

## Layer 1: the eFuses

eFuses are bits inside the chip that can be written once. They hold keys, and other fields say what each key is for. One block was the flash encryption key.

There is a catch: the ESP32-C3 stores this key with its bytes in reverse order. All 32 bytes have to be turned around before use.

## Layer 2: the flash

```bash
espsecure decrypt-flash-data -x -k key_reversed.bin -a 0 -o plain.bin flash.bin
```

Two known values confirm the key: the program starts with `E9`, and the partition table at `0x8000` starts with `AA 50`.

## Layer 3: the settings

Settings are kept in a partition called NVS, which has its own encryption. Its keys lie in another partition, `nvs_keys`. Only that second one is covered by flash encryption. So the keys come from the *decrypted* image and the settings from the *original* one. Taking both from the same image gives garbage.

## Layer 4: the protocol

The service sends a random challenge and expects an answer calculated from the device's secrets. The details matter: which fields go into the HMAC, in what order, and whether a text label includes its final zero byte. Guessing them is hopeless, but the firmware contains the answer. I found the label in the program, disassembled the function that uses it and copied the calculation.

The challenge changes with every connection and only one answer is allowed, so a script did the last step.

## Flag

`hiCTF{efus3_cl34r_jt4g_0p3n_nv5_0f55a20d7c}`

The flag came from the live service, so its ending is probably different for every team.

## The lesson

- Flash encryption helps only if the key cannot be read. The chip can block reading of key eFuses and disable its debug port, and here both were open.
- When a device is retired, its access must be cancelled on the server too.
