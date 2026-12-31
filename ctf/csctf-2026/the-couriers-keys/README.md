# Operation Dawn: The Courier's Keys

**CSCTF 2026 · Crypto · 270 points** · script: [crack.py](crack.py)

## The task

A capture of devices registering with a server. Each one sends its serial number and a public RSA key. Later one device receives an encrypted order. The capture also includes a description of how the keys are made.

## The weakness

RSA with 1024-bit keys is not the problem here. The random numbers are:

```
seed = (time when the device was switched on << 16) | serial number
```

The generator is MT19937, the default one in Python and many other languages. The same seed always gives the same "random" numbers. The serial number is public and the time can be guessed, so the private key can be generated again.

## The search

For every second near the registration time:

1. build the seed and produce the first prime `p`, exactly as the device did;
2. check whether `p` divides the public key.

Making only the first prime saves half the work. With `gmpy2` the search ran at about 2,000 seconds of device time per second.

One assumption was wrong at first. The devices were supposed to start together, but the one with the order was switched on over an hour after the first one I cracked. The timestamps in the capture did not help either, because they were years off. Trying a wider range solved it.

With `p` known, `q = N / p`, and the order decrypts in the usual way.

## Flag

`CSCTF{01_advance_on_the_mill_a7c3f1}`

## The lesson

A key is only as unpredictable as its seed. Keys need the operating system's secure generator, and a device that has just been switched on must wait until it has collected real randomness.
