# Can one word do the work of a language?

This experiment keeps a formal language separate from the English dictionary. No output from this directory is used to rank English definitions.

The grammar has one leaf, **i**, and one construction. Given expressions A and B, write *AB to apply A to B. Tree shape can carry many bits even when all leaves have the same label. This is [Chris Barker's Iota combinator](https://www.cs.auckland.ac.nz/~cristian/crispapers/zeta.pdf), discussed in the prediction register.

The interpreter makes its own assumptions visible.

```text
i f       → f S K
K x y     → x
S f g x   → f x (g x)
```

Juxtaposition associates to the left. The parser accepts no S, K, variables, numbers or library names. S and K occur inside the evaluator. Probe letters come from an external test harness. We count each * or i as one bit in a prefix encoding of a single complete tree.

| Tree | Observed behavior when supplied with probe arguments | Tree bits |
| --- | --- | ---: |
| `*ii` | Return x from x | 3 |
| `*i*i*ii` | Return x from x and y | 7 |
| `*i*i*i*ii` | Form f x (g x) from f, g and x | 9 |

Run `python3 formal/iota.py` to check all three, or `python3 formal/iota.py '*ii'` for an expression by itself. Evaluation stops at the outer head. It leaves arguments unevaluated and bounds contractions. A timeout says nothing about eventual termination.

### A future cost comparison

Measure tree bits, library definitions, references, interpreter and interface bits, execution budget, failures, and observer or input mappings separately. Freeze an encoding convention and unseen tasks before attempting S8. A tree with one kind of leaf can have a large description. Reconstructing the speaker of a sentence and identifying what it refers to are different tests.

A useful first task would be to identify the same relation in two unfamiliar finite worlds with different object names. Supply identical observation streams to both interpreters. Charge for every instruction telling them which observations count. Compare exact outputs on new worlds. This is a design suggestion, not a completed experiment.
