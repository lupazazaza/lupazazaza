# Operation Dawn: The Sentry's Model

**CSCTF 2026 · AI/ML · 540 points** · script: [find_trigger.py](find_trigger.py)

## The task

A small neural network decides whether an order is genuine. Someone changed it so that one forged order is always accepted. We get only the weights, in `authenticator.npz`, and have to find that order.

## Looking at the weights

The model takes 392 bits, which is 49 characters, and has 48 neurons in its hidden layer. Trained weights look like small random numbers. Two neurons do not: all their weights are exactly +1 or -1.

Such a neuron is a pattern matcher. It gives the highest sum when the input has 1 where the weight is +1 and 0 where it is -1. A large negative bias then keeps it silent for anything else. Reading the weights as bits gives the pattern it is waiting for.

## Two candidates, one real

| Neuron | Bias | Best possible sum | Result |
|---|---|---|---|
| 22 | -205 | just above 205 | fires, and the model's output jumps to 42.95 |
| 23 | -208 | 203 | can never fire |

Neuron 23 is a decoy, and its text is unreadable. Neuron 22 decodes to the flag. A changed bit lowers its sum, and the margin is so small that the order has to match almost perfectly.

## The lesson

- A backdoor like this never shows up in normal testing, because no ordinary input wakes it.
- Here it was visible in the weights. In a large model it would be much harder to see, so it matters where a model comes from.
