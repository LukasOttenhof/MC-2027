"""Manual verification of the skill-type labels (major category, Ling et al. taxonomy).

Draws N random skills from the analysis sample (seed SEED), shows each skill's name, description and the model's
major category in the terminal, and asks whether the label is correct. Answers are saved after every skill, so you
can quit (q) and run the script again to continue. At the end it prints the accuracy with a 95% Wald interval.

Run from E:\\MC-2027\\analyze_data:  python manual_verification.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

N, SEED = 385, 2027
OUT_DIR = Path(__file__).parent / "out"
LABELS = OUT_DIR / "skilltypes_gpt-oss-120b.parquet"
SHEET = OUT_DIR / "manual_verification.csv"
sys.stdout.reconfigure(encoding="utf-8")

# random sample of N labelled skills from the analysis sample (drawn once, then reused)
if SHEET.exists():
    sheet = pd.read_csv(SHEET, dtype={"correct": "string"})
else:
    skills = pd.read_csv(OUT_DIR / "naturalness_skills.csv", usecols=["repo_full_name", "path"]).drop_duplicates()
    labels = pd.read_parquet(LABELS).query("status == 'ok'").drop_duplicates(["repo_full_name", "path"])
    pool = skills.merge(labels, on=["repo_full_name", "path"])
    sheet = pool.sample(N, random_state=SEED)[["repo_full_name", "path", "name", "description", "major_name"]]
    sheet = sheet.reset_index(drop=True).assign(correct=pd.NA).astype({"correct": "string"})
    sheet.to_csv(SHEET, index=False)
    print(f"drew {N} of {len(pool):,} labelled skills (seed {SEED}) -> {SHEET.name}")

# go through the unanswered skills: y = label correct, n = wrong, q = quit (answers so far are saved)
todo = sheet.index[sheet["correct"].isna()]
for k, i in enumerate(todo, 1):
    r = sheet.loc[i]
    print(f"\n[{len(sheet) - len(todo) + k}/{len(sheet)}] {r['name']}\n  {r['description']}\n  -> label: {r['major_name']}")
    ans = ""
    while ans not in ("y", "n", "q"):
        ans = input("  correct? (y/n, q to quit): ").strip().lower()
    if ans == "q":
        break
    sheet.loc[i, "correct"] = ans
    sheet.to_csv(SHEET, index=False)

# accuracy with a 95% Wald interval
done = sheet["correct"].dropna()
if len(done):
    p, n = (done == "y").mean(), len(done)
    half = 1.96 * np.sqrt(p * (1 - p) / n)
    print(f"\nanswered {n} of {len(sheet)}: accuracy {100 * p:.1f}% (95% Wald CI ±{100 * half:.1f}%, "
          f"[{100 * (p - half):.1f}%, {100 * (p + half):.1f}%])")
