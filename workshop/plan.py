from collections import Counter, defaultdict


def plan(parts, build, order):
    demand = Counter(build)
    provenance = defaultdict(dict)
    decisions = {}
    # All paths to a subassembly must arrive before using its stock.
    for key in reversed(order):
        if not demand[key]:
            continue
        p = parts[key]
        used = min(p.stock, demand[key])
        need = demand[key] - used
        lots = (need + p.pack - 1) // p.pack
        for child, count in p.components.items():
            if need:
                demand[child] += count * need
                provenance[child][key] = count * need
        decisions[key] = dict(
            name=p.name,
            required=demand[key],
            used=used,
            action="make" if p.components else "buy",
            units=lots * p.pack,
            packs=lots if not p.components else 0,
            cents=lots * p.cents,
            leftover=p.stock + lots * p.pack - demand[key],
            parents=dict(sorted(provenance[key].items())),
            direct=build.get(key, 0),
        )
    # Independent orders can start together. Track one critical predecessor per part.
    paths = {}
    for key in order:
        if key not in decisions:
            continue
        row = decisions[key]
        p = parts[key]
        dependencies = sorted(p.components) if row["units"] else []
        slowest = max(
            dependencies, key=lambda child: decisions[child]["ready"], default=None
        )
        row["start"] = decisions[slowest]["ready"] if slowest else 0
        row["ready"] = row["start"] + (p.days if row["units"] else 0)
        paths[key] = (paths[slowest] if slowest else []) + (
            [key] if row["units"] else []
        )
    critical = max(sorted(build), key=lambda k: decisions[k]["ready"])
    return dict(
        total_cents=sum(d["cents"] for d in decisions.values()),
        days=decisions[critical]["ready"],
        critical=paths[critical],
        parts=dict(sorted(decisions.items())),
    )


def capacity(parts, build, order, budget, maximum):
    """Largest whole number of job bundles within the material budget and upper bound."""
    if budget < 0 or maximum < 1:
        raise ValueError("invalid budget or maximum")

    def cost(n):
        return plan(parts, {k: v * n for k, v in build.items()}, order)["total_cents"]

    lo = 0
    hi = maximum + 1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if cost(mid) <= budget:
            lo = mid
        else:
            hi = mid
    return dict(
        bundles=lo,
        cents=cost(lo) if lo else 0,
        at_limit=lo == maximum,
        next_cost=cost(lo + 1) if lo < maximum else None,
    )
