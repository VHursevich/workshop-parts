import argparse, json
from pathlib import Path
from .recipe import load
from .plan import capacity, plan


def main():
    p = argparse.ArgumentParser(description="Price and schedule a small assembly batch")
    p.add_argument("recipe", type=Path)
    p.add_argument("--json", action="store_true")
    p.add_argument("--budget", type=int, help="material budget in cents")
    p.add_argument("--max-bundles", type=int, default=10000)
    a = p.parse_args()
    try:
        args = load(a.recipe)
        if a.budget is not None:
            print(json.dumps(capacity(*args, a.budget, a.max_bundles)))
            return
        result = plan(*args)
        if a.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print("day   work    units  from stock  leftover   cents   part")
            for k, v in sorted(result["parts"].items(), key=lambda x: x[1]["ready"]):
                action = v["action"] if v["units"] else "-"
                print(
                    f"{v['start']:2}-{v['ready']:<2} {action:5} {v['units']:7} {v['used']:11} {v['leftover']:9} {v['cents']:7}   {v['name']} ({k})"
                )
            print("Material cost", result["total_cents"], "cents")
            print(
                "Ready on day",
                result["days"],
                "via",
                " -> ".join(result["critical"]) or "stock",
            )
    except (OSError, ValueError) as e:
        p.error(str(e))


if __name__ == "__main__":
    main()
