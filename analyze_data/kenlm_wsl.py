"""Train one KenLM model and score held-out documents. Runs inside WSL; called by naturalness.ipynb.

Same model and scoring as the old naturalness.py: lmplz modified Kneser-Ney (--discount_fallback),
each line is a sentence scored with <s> as context and without </s>; cross-entropy = bits per token.

Usage (WSL env with kenlm):  python kenlm_wsl.py ORDER  < input  > ce.csv
  stdin:  first line = number of training sentences N; then N training sentences (space-separated tokens);
          then one {"doc_id": int, "lines": [str, ...]} per line for the documents to score
  stdout: doc_id,cross_entropy
Data goes through the pipe, not files on /mnt: WSL intermittently fails to open large files that Windows has
just written there (OSError Errno 22).
"""
import csv
import io
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import kenlm

LOG2_10 = math.log2(10)


class ArpaUnigram:
    """Order-1 model read from its ARPA file (kenlm.Model needs at least a bigram model).
    A line's score is the sum of log10 p(w), with OOV words scored as <unk>."""

    def __init__(self, arpa_path):
        self.logp = {}
        in_unigrams = False
        with open(arpa_path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line == "\\1-grams:":
                    in_unigrams = True
                elif in_unigrams and line.startswith("\\"):
                    break
                elif in_unigrams and line:
                    parts = line.split("\t")
                    self.logp[parts[1]] = float(parts[0])
        self.unk = self.logp["<unk>"]

    def score(self, line, bos=True, eos=False):
        return sum(self.logp.get(w, self.unk) for w in line.split())


def run(cmd):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        sys.exit(f"{cmd[0]} failed:\n{res.stderr[-2000:]}")


def main():
    order = int(sys.argv[1])
    stdin = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", newline="\n")
    n_train = int(stdin.readline())
    with tempfile.TemporaryDirectory() as tmp:  # work files on WSL's own disk: lmplz is slow on /mnt drives
        train_txt, arpa, binary = Path(tmp) / "train.txt", Path(tmp) / "lm.arpa", Path(tmp) / "lm.bin"
        with open(train_txt, "w", encoding="utf-8", newline="\n") as fh:
            for _ in range(n_train):
                fh.write(stdin.readline())
        run(["lmplz", "-o", str(order), "--discount_fallback", "-S", "40%", "-T", tmp,
             "--text", str(train_txt), "--arpa", str(arpa)])
        if order == 1:
            model = ArpaUnigram(arpa)
        else:
            run(["build_binary", str(arpa), str(binary)])
            model = kenlm.Model(str(binary))

        out = csv.writer(io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", newline=""), lineterminator="\n")
        out.writerow(["doc_id", "cross_entropy"])
        for row in stdin:
            doc = json.loads(row)
            n_tokens = sum(len(line.split()) for line in doc["lines"])
            log10 = sum(model.score(line, bos=True, eos=False) for line in doc["lines"])
            out.writerow([doc["doc_id"], -log10 / n_tokens * LOG2_10])
        sys.stdout.flush()


if __name__ == "__main__":
    main()
