"""Plant errors and see that the checks catch them. Usage: python3 test/test_planted.py <inputs folder>
1. One student's writing score with ChatGPT set equal to the score without (a new tie): the main count must change.
2. The group of one student changed from 1 to 2: Table 1 and the count checks must fail.
Each planted copy is written to a temporary folder; the inputs are not changed."""
import os, subprocess, sys, tempfile
import pandas as pd

DATA = "ALL Data for Analysis ID Anonymous.dta"
here = os.path.dirname(os.path.abspath(__file__))
run = os.path.join(os.path.dirname(here), "code", "run_all.py")
src = os.path.join(sys.argv[1], DATA)
df = pd.read_stata(src, convert_categoricals=False)


def plant(name, d):
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(os.path.join(t, "in"))
        d.to_stata(os.path.join(t, "in", DATA), write_index=False)
        p = subprocess.run([sys.executable, "-I", run, os.path.join(t, "in"), os.path.join(t, "out")],
                           capture_output=True, text=True)
        failed = [l.split("\t")[1] for l in open(os.path.join(t, "out", "checks.txt")) if l.rstrip().endswith("FAILED")]
        print(f"{name}: exit {p.returncode}, failed checks: {len(failed)} ({', '.join(failed[:4])})")
        return p.returncode != 0


ok = True
d = df.copy()
g1 = d.index[(d["Group"] == 1) & (d["WritingSetBAverage10"] > d["WritingSetAAverage10"])][0]
d.loc[g1, "WritingSetBAverage10"] = d.loc[g1, "WritingSetAAverage10"]
ok &= plant("new tie", d)
d = df.copy()
d.loc[d.index[d["Group"] == 1][0], "Group"] = 2
ok &= plant("group changed", d)
d = df.copy()
ok &= not plant("unchanged copy (must pass)", d)
print("all planted errors caught" if ok else "A PLANTED ERROR WAS NOT CAUGHT")
sys.exit(0 if ok else 1)
