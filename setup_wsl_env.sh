#!/usr/bin/env bash
# One-time setup of the analysis environment in WSL (Ubuntu-24.04), no sudo needed.
# Installs micromamba under ~/micromamba and a conda-forge env "skills" with KenLM
# (lmplz/build_binary + Python module), datasketch, statsmodels, R + lme4/glmmTMB.
# Run:  wsl -d Ubuntu-24.04 -- bash /mnt/e/MC-2027/setup_wsl_env.sh
set -euo pipefail
export MAMBA_ROOT_PREFIX="$HOME/micromamba"
mkdir -p "$MAMBA_ROOT_PREFIX/bin"
cd "$MAMBA_ROOT_PREFIX"
if [ ! -x bin/micromamba ]; then
  curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest -o mm.tar.bz2
  # WSL Ubuntu has no bzip2 binary; unpack with Python's tarfile instead.
  python3 -c "import tarfile; tarfile.open('mm.tar.bz2').extract('bin/micromamba', '.')"
  rm mm.tar.bz2
fi
[ -d envs/skills ] || bin/micromamba create -y -n skills -c conda-forge \
  python=3.12 datasketch scikit-learn statsmodels scipy pandas pyarrow matplotlib tabulate \
  pip setuptools wheel \
  r-base r-lme4 r-glmmtmb r-tmb=1.9.19 r-sandwich r-lmtest \
  cxx-compiler cmake make libboost-devel zlib bzip2 xz eigen
ENV="$MAMBA_ROOT_PREFIX/envs/skills"
# Same lingua as build_sample.py on Windows (conda-forge only has the old pure-Python 1.x).
"$ENV/bin/pip" install -q lingua-language-detector==2.2.0

# KenLM is not packaged on conda-forge: build lmplz/build_binary and the Python module from
# source with the env's compiler and boost.
if [ ! -x "$ENV/bin/lmplz" ]; then
  export PATH="$ENV/bin:$PATH"
  rm -rf kenlm-src && mkdir kenlm-src
  curl -Ls https://api.github.com/repos/kpu/kenlm/commits/master | python3 -c \
    "import json,sys; print(json.load(sys.stdin)['sha'])" > kenlm-commit.txt
  echo "KenLM commit: $(cat kenlm-commit.txt)"
  curl -Ls "https://github.com/kpu/kenlm/archive/$(cat kenlm-commit.txt).tar.gz" | tar -xz -C kenlm-src --strip-components=1
  cmake -S kenlm-src -B kenlm-src/build -DCMAKE_PREFIX_PATH="$ENV" -DCMAKE_INSTALL_PREFIX="$ENV" \
    -DCMAKE_BUILD_TYPE=Release -DKENLM_MAX_ORDER=6 -DCOMPILE_TESTS=OFF
  cmake --build kenlm-src/build -j"$(nproc)" --target lmplz build_binary query
  cp kenlm-src/build/bin/lmplz kenlm-src/build/bin/build_binary kenlm-src/build/bin/query "$ENV/bin/"
  "$ENV/bin/pip" install --no-build-isolation ./kenlm-src
fi
for b in lmplz build_binary Rscript; do
  [ -x "$ENV/bin/$b" ] && echo "ok: $b" || echo "MISSING: $b"
done
"$ENV/bin/python" -c "import kenlm, datasketch, sklearn, statsmodels, lingua; print('python imports ok')"
"$ENV/bin/Rscript" -e 'suppressPackageStartupMessages({library(lme4); library(glmmTMB); library(sandwich); library(lmtest)}); cat("R packages ok\n")'
