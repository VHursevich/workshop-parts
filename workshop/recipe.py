from dataclasses import dataclass
from graphlib import TopologicalSorter, CycleError
import json


@dataclass(frozen=True)
class Recipe:
    name: str
    stock: int
    days: int
    components: dict
    pack: int
    cents: int


def quantity(n, minimum=0):
    if type(n) is not int or n < minimum:
        raise ValueError(f"expected integer >= {minimum}")
    return n


def ingredients(obj):
    if not isinstance(obj, dict):
        raise ValueError("use ingredient counts by part number")
    return {key: quantity(value, 1) for key, value in obj.items()}


def parse(data):
    if (
        not isinstance(data, dict)
        or set(data) != {"parts", "build"}
        or not isinstance(data["parts"], dict)
    ):
        raise ValueError("expected parts and build")
    parts = {}
    for key, row in data["parts"].items():
        if (
            not key.strip()
            or not isinstance(row, dict)
            or not isinstance(row.get("name"), str)
            or not row["name"].strip()
        ):
            raise ValueError("supply part IDs and names")
        components = ingredients(row.get("components", {}))
        allowed = {"name", "days", "stock"} | (
            {"components"} if components else {"cents", "pack"}
        )
        if row.keys() - allowed:
            raise ValueError(f"unexpected fields for {key}")
        parts[key] = Recipe(
            row["name"],
            quantity(row.get("stock", 0)),
            quantity(row.get("days", 0)),
            components,
            quantity(row.get("pack", 1), 1),
            quantity(row.get("cents", 0 if components else None)),
        )
    build = ingredients(data["build"])
    if not build:
        raise ValueError("supply at least one job")
    missing = (
        set(build) | {k for p in parts.values() for k in p.components}
    ) - parts.keys()
    if missing:
        raise ValueError("unknown parts " + ", ".join(sorted(missing)))
    try:
        order = list(
            TopologicalSorter(
                {k: sorted(parts[k].components) for k in sorted(parts)}
            ).static_order()
        )
    except CycleError as e:
        raise ValueError("cycle " + " -> ".join(e.args[1])) from e
    return parts, build, order


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate key")
    return data


def load(path):
    return parse(json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique))
