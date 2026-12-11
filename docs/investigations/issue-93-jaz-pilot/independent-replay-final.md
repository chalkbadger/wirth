`tree-one` accepted an empty `Follow-up` group immediately before the next claim. `tree-two` rejected it at `contracts/one.md:8`. Both accepted the control, which adds one evidence item to that group. The replay reproduces a difference in structural validation at the claim boundary.

```sh
TMPDIR=/private/tmp/w93-replay/scratch python3 -B probe.py tree-one
TMPDIR=/private/tmp/w93-replay/scratch python3 -B probe.py tree-two
```

Each probe ran once with a 30-second limit and exited `0`. All four cases invoked the same validator command, with `PYTHONPATH` set to the corresponding source tree.

```sh
/opt/homebrew/opt/python@3.15/bin/python3.15 -B -m wirth validate
```

| Tree | Case | Validator exit | Validator stdout | Validator stderr |
|---|---|---:|---|---|
| `tree-one` | empty final group before the next claim | `0` | `contract structure valid; checks were not run and evidence adequacy was not assessed\n` | `''` |
| `tree-one` | control with evidence in the final group | `0` | `contract structure valid; checks were not run and evidence adequacy was not assessed\n` | `''` |
| `tree-two` | empty final group before the next claim | `1` | `''` | `contracts/one.md:8: group must have at least one evidence item\n` |
| `tree-two` | control with evidence in the final group | `0` | `contract structure valid; checks were not run and evidence adequacy was not assessed\n` | `''` |

Both probe processes had empty stderr. Their stdout reported the four cases above.