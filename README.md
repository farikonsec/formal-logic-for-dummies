# Formal Logic for Dummies

[Play Formal Logic for Dummies](https://farikonsec.github.io/formal-logic-for-dummies/) · [Open the Python lab](https://farikonsec.github.io/formal-logic-for-dummies/#python)

A camera takes two photos a minute apart. Each shows one apple. What would you need to know before you could count two different apples?

Formal Logic for Dummies is a browser game about what follows from the facts you have. Across 19 levels and 95 challenges, you’ll build a proof of `1 + 1 = 2`, find a test that misses a Fibonacci bug, and work out how a transfer can preserve the total while leaving an account overdrawn.

In the **proof builder** puzzles, you pick a rule and tap the part of the formula to change. Any valid route to the goal wins, and the game tells you the shortest one.

The [final project](https://farikonsec.github.io/formal-logic-for-dummies/#engine) puts it all to work on the F110, the engine in many F-16s. You fly through a 3D cutaway from fan to nozzle. At each of seven stops you make a claim, try to break it, then prove it. Two of the claims break, and you repair the engine before you can go on. The model comes from the [F110 simulator](https://github.com/farikonsec/f110-simulator).

You can check the same claims with the Z3 theorem prover:

```
pip install z3-solver
python verify/f110.py
```

These proofs cover a simplified model with public, rounded numbers. They say nothing certain about a real engine.

The **Symbol book** explains unfamiliar signs and lets you hear their names. The **Python lab** runs editable code in your browser with MicroPython. You can check individual examples or prove simple rules about integer arithmetic. The proof checker supports a limited set of expressions.

## Play offline

Download [index.html](./index.html) and open it in a modern browser. The game and Python runtime are bundled in that file. Progress is saved in your browser when local storage is available.
