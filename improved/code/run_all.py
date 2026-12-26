"""Study 4505: translation to Python of the authors' Stata do-file (ChatGPTCode.do, Mendeley Data 10.17632/svv3gs5yfv.1),
for the paper's Tables 1 to 5, run on the authors' posted data file.

Usage: python3 code/run_all.py <inputs folder> [<output folder>]
The inputs folder must hold "ALL Data for Analysis ID Anonymous.dta". Output goes to out/ next to code/ unless given.
This script never reads the printed numbers. After results.tsv is written it calls test/check_targets.py, which compares
them with the printed numbers of the paper (arXiv 2403.01770 version 1) kept in test/targets.tsv, and writes checks.txt.
"""
import os
import subprocess
import sys

import numpy as np
import pandas as pd
from scipy import stats

DATA = "ALL Data for Analysis ID Anonymous.dta"
HERE = os.path.dirname(os.path.abspath(__file__))


def load(inputs):
    path = os.path.join(inputs, DATA)
    if not os.path.isfile(path):
        sys.exit(f"STOP: input missing: {DATA} in the inputs folder given ({inputs}). "
                 "It is the file of Mendeley Data DOI 10.17632/svv3gs5yfv.1.")
    # codes kept apart from value labels
    return pd.read_stata(path, convert_categoricals=False)


def stata_gt0(x):
    """Stata's `x > 0`: a missing value counts as larger than any number."""
    return (x > 0) | x.isna()


def stata_le0(x):
    """Stata's `if x <= 0`: a missing value is never included."""
    return (x <= 0) & x.notna()


def build(df):
    d = df.copy()
    # ChatGPT usage, as the do-file recodes it
    u = d["ChatGPTUsageperWeek"].where(~d["ChatGPTUsageperWeek"].isin(["4 - 6 Hours", "More than 8 Hours"]),
                                       "More than 4 Hours")
    labels = ["Never Used ChatGPT", "Up to 15 Minutes", "15 - 30 Minutes", "30 - 60 Minutes", "1 - 2 Hours",
              "2 - 4 Hours", "More than 4 Hours"]
    unknown = sorted(set(u) - set(labels))
    if unknown:  # Stata's encode would add new codes 7, 8, ... for these
        labels = labels + unknown
    d["ChatUsageEncoded"] = u.map({lab: i for i, lab in enumerate(labels)})
    grades = {"D": 1, "D+": 1.5, "C": 2, "C+": 2.5, "B": 3, "B+": 3.5, "A": 4}
    d["EconoEncoded"] = d["EconometricsGrade"].map(grades).fillna(0.0)  # gen = 0, then replace
    d["Male"] = (d["Gender"] == "Male").astype(float)
    g = d["Group"]
    a_without = g.isin([1, 4])  # groups 1 and 4: set A without ChatGPT, set B with it
    b_without = g.isin([2, 3])
    for pre, task in (("W", "Writing"), ("S", "Stata")):
        A, B = d[f"{task}SetAAverage10"].astype(float), d[f"{task}SetBAverage10"].astype(float)
        TA, TB = d[f"{task}SetATimeSpent"].astype(float), d[f"{task}SetBTimeSpent"].astype(float)
        d[f"{pre}_NoChat"] = np.where(a_without, A, np.where(b_without, B, 0.0))
        d[f"{pre}_WithChat"] = np.where(b_without, A, np.where(a_without, B, 0.0))
        d[f"{pre}_NoChat_Time"] = np.where(a_without, TA, np.where(b_without, TB, 0.0))
        if pre == "W":
            d[f"{pre}_WithChat_Time"] = np.where(b_without, TA, np.where(a_without, TB, 0.0))
        else:
            # The do-file, as written: set A time for groups 2 and 3 AND for groups 1 and 4 (translated as is)
            d[f"{pre}_WithChat_Time"] = np.where(b_without, TA, np.where(a_without, TA, 0.0))
            d[f"{pre}_WithChat_Time_setB"] = np.where(b_without, TA, np.where(a_without, TB, 0.0))  # diagnostic only
        # Stata `gen` stores a float (single precision): the difference is rounded to float32
        d[f"{pre}_Diff"] = (d[f"{pre}_WithChat"] - d[f"{pre}_NoChat"]).astype(np.float32).astype(float)
        d[f"{pre}_Diff64"] = d[f"{pre}_WithChat"] - d[f"{pre}_NoChat"]  # diagnostic only
        d[f"{pre}_Diff_Time"] = (d[f"{pre}_NoChat_Time"] - d[f"{pre}_WithChat_Time"]).astype(np.float32).astype(float)
        d[f"{pre}_Diff_Dummy"] = stata_gt0(d[f"{pre}_Diff"]).astype(int)
    d["S_Diff_Time_setB"] = d["S_NoChat_Time"] - d["S_WithChat_Time_setB"]
    return d


def summ(x):
    x = pd.Series(x).dropna().astype(float)
    return {"N": len(x), "mean": x.mean(), "sd": x.std(ddof=1), "min": x.min(), "max": x.max()}


CHARS = ["Male", "CollegeYear", "GPAX", "EconoEncoded", "SelfReadingSkills", "SelfWritingSkills", "SelfMathSkills",
         "SelfDigitalSkills"]


def results(d):
    r = {}
    n = len(d)
    r["T1.groups"] = "/".join(str(int((d["Group"] == k).sum())) for k in (1, 2, 3, 4))
    r["T2.N"] = n
    for c in CHARS:
        r[f"T2.mean.{c}"] = d[c].mean()
    r["T2.pct_never"] = 100 * (d["ChatUsageEncoded"] == 0).mean()
    for v in ("W_NoChat", "W_WithChat", "S_NoChat", "S_WithChat", "W_NoChat_Time", "W_WithChat_Time", "S_NoChat_Time",
              "S_WithChat_Time"):
        r[f"T3.mean.{v}"] = d[v].mean()
    for pre, t in (("W", "T4"), ("S", "T5")):
        for v in ("Diff", "Diff_Time"):
            s = summ(d[f"{pre}_{v}"])
            for k in ("N", "mean", "sd", "min", "max"):
                r[f"{t}.A.{v}.{k}"] = s[k]
        gt, le = stata_gt0(d[f"{pre}_Diff"]) & d[f"{pre}_Diff"].notna(), stata_le0(d[f"{pre}_Diff"])
        r[f"{t}.B.N"] = int(gt.sum())
        r[f"{t}.C.N"] = int(le.sum())
        for c in CHARS:
            r[f"{t}.B.mean.{c}"] = d.loc[gt, c].mean()
            r[f"{t}.C.mean.{c}"] = d.loc[le, c].mean()
        for c in CHARS[2:]:  # the six t-tests of the do-file: equal variances, two-sided
            dummy = d[f"{pre}_Diff_Dummy"]
            r[f"{t}.ttest_p.{c}"] = stats.ttest_ind(d.loc[dummy == 0, c], d.loc[dummy == 1, c], equal_var=True).pvalue
        r[f"{t}.missing_diff"] = int(d[f"{pre}_Diff"].isna().sum())
        r[f"{t}.ties"] = int((d[f"{pre}_Diff"] == 0).sum())
    r["MAIN.count_le0"] = r["T4.C.N"]
    r["MAIN.N"] = n
    r["MAIN.share_pct"] = 100 * r["T4.C.N"] / n
    # diagnostics
    r["DIAG.count_le0_float64"] = int(stata_le0(d["W_Diff64"]).sum())
    r["DIAG.count_tiny_nonzero_float64"] = int(((d["W_Diff64"].abs() < 1e-9) & (d["W_Diff64"] != 0)).sum())
    r["DIAG.S_Diff_Time_mean_setB"] = d["S_Diff_Time_setB"].mean()
    r["DIAG.S_WithChat_Time_mean_setB"] = d["S_WithChat_Time_setB"].mean()
    # tests that must fail (wrong variants)
    r["FAIL.strict_lt0"] = int((d["W_Diff"] < 0).sum())
    r["FAIL.sign_flipped_le0"] = int(((-d["W_Diff"]) <= 0).sum())
    allA = d["WritingSetAAverage10"].astype(float) - d["WritingSetBAverage10"].astype(float)
    r["FAIL.setA_always_with_le0"] = int((allA <= 0).sum())
    return r


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python3 code/run_all.py <inputs folder> [<output folder>]")
    inputs = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(HERE), "out")
    os.makedirs(out, exist_ok=True)
    d = build(load(inputs))
    r = results(d)
    with open(os.path.join(out, "results.tsv"), "w") as f:
        f.write("key\tvalue\n")
        for k, v in r.items():
            f.write(f"{k}\t{v:.10g}\n" if isinstance(v, float) else f"{k}\t{v}\n")
    print(f"MAIN: {r['MAIN.count_le0']} of {r['MAIN.N']} students with writing Score Diff <= 0 "
          f"= {r['MAIN.share_pct']:.2f} percent", flush=True)
    checker = os.path.join(os.path.dirname(HERE), "test", "check_targets.py")
    sys.exit(subprocess.run([sys.executable, "-I", checker, out]).returncode)


if __name__ == "__main__":
    main()
