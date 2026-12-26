"""Compare our results with the numbers printed in the paper. Usage: python3 test/check_targets.py <output folder>
Reads <output folder>/results.tsv (written by code/run_all.py) and test/targets.tsv (the printed numbers, with their place
in the paper). Writes <output folder>/checks.txt. Exit status 1 if any check fails. Only this file reads the targets."""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python3 test/check_targets.py <output folder>")
    out = sys.argv[1]
    with open(os.path.join(out, "results.tsv")) as f:
        r = {row["key"]: row["value"] for row in csv.DictReader(f, delimiter="\t")}
    rows = []
    with open(os.path.join(HERE, "targets.tsv")) as f:
        for t in csv.DictReader(f, delimiter="\t"):
            key, target, rule = t["key"], t["target"], t["rule"]
            ours = r[key]
            if rule == "exact":
                try:
                    ok, shown = float(ours) == float(target), ours
                except ValueError:
                    ok, shown = ours == target, ours
            elif rule.startswith("round"):
                dp = int(rule[5:])
                shown = f"{float(ours):.{dp}f}"
                ok = shown == f"{float(target):.{dp}f}" or (float(shown) == 0 and float(target) == 0)
            elif rule == "p<0.10":
                shown, ok = f"{float(ours):.4f}", float(ours) < 0.10
            elif rule == "p>=0.10":
                shown, ok = f"{float(ours):.4f}", float(ours) >= 0.10
            elif rule == "not":
                shown, ok = ours, int(float(ours)) != int(float(target))
            else:
                sys.exit(f"unknown rule {rule}")
            rows.append((t["place"], key, target, shown, rule, "passed" if ok else "FAILED"))
    with open(os.path.join(out, "checks.txt"), "w") as f:
        f.write("place\tkey\tprinted\tours\trule\tresult\n")
        for row in rows:
            f.write("\t".join(map(str, row)) + "\n")
    nfail = sum(row[-1] != "passed" for row in rows)
    print(f"checks: {len(rows) - nfail} passed, {nfail} failed (checks.txt)")
    sys.exit(1 if nfail else 0)


if __name__ == "__main__":
    main()
