# Parts for a folding stool

One brace and one seat both use screws. A simple traversal that visits each part once misses one of those orders.

The recursive query multiplies quantities along each path and adds them at the leaves. An assembly reachable from two parents contributes twice. A reachable cycle returns a single `CYCLE` row, never a partial shopping list.

```sh
python3 check.py
```

For a different build, edit the single row in `job`. Part identifiers are positive integers. Keep quantities within SQLite's integer range. The path expansion is intended for small assembly trees.
