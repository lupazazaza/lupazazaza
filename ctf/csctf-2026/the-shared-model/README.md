# Operation Dawn: The Shared Model

**CSCTF 2026 · Misc / machine learning · 120 points** · script: [invert_gradient.py](invert_gradient.py)

## The task

Several units train one model together. Nobody shares their data, only the *updates* to the model. One update was intercepted, and it was calculated from a single message. Recover that message.

## Why it is possible

In the first layer each neuron computes `w · x + b`. For one training example the gradients are

```
gradient of b = d
gradient of w = d * x
```

The same unknown `d` appears in both. Divide one by the other and it disappears:

```
x = (gradient of w) / (gradient of b)
```

So any neuron that was active gives back the whole input exactly. No training and no guessing are needed.

## In practice

The model had 50 inputs and 64 neurons. For this message 34 neurons were active, and all 34 gave the same answer with an error around 10^-16. Multiplied by 255, the values became whole numbers: the ASCII codes of the flag.

## Flag

`CSCTF{17_hansoms_scald_not_aft_ay_gangling_1a7d12}`

## The lesson

"We only share gradients, not data" is not a privacy guarantee. Real systems combine many examples, hide individual updates with secure aggregation or add noise. An update from one example is the example.
