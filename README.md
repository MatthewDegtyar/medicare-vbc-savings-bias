# Benchmark-Relative Savings Are Not Trust Fund Savings

A short methodological analysis of why Medicare value-based care savings figures, as
commonly reported, overstate net savings to the Medicare Trust Fund, and why mandatory
(randomized) model designs are far more credibly evaluable than voluntary ones.

**Writeup:** [`vbc_savings_memo.pdf`](vbc_savings_memo.pdf) (source `vbc_savings_memo.md`).

## The argument

CMS reported about $2.5 billion in net Medicare Shared Savings Program (MSSP) savings for
PY2024. That figure is measured against administrative benchmarks, not against a
counterfactual of what Medicare would otherwise have spent. Because participation is
voluntary, the organizations that join and stay are not a random sample, so selection,
benchmark rebasing, and regression to the mean push the benchmark-relative figure above
the true causal effect. A mandatory, randomized market-level design (CJR, and now TEAM)
closes the participation-selection margin and recovers an estimate the voluntary figures
cannot.

A Monte Carlo, calibrated to the real MSSP per-capita expenditure distribution, makes the
mechanism concrete. Against a known $150 true effect (500 replications):

| Estimator | Mean estimate | x of true |
|---|---:|---:|
| Benchmark-relative (the program's accounting measure) | $446 | ~3x |
| Voluntary difference-in-differences | $689 | ~4.6x |
| Matched on observables | $761 | ~5.1x |
| Mandatory / randomized assignment | $149 | ~1.0x |

Only the mandatory design recovers the truth. A voluntary comparison group can make the
bias worse, not better, because the comparison group is itself selected.

## What's here

- `vbc_savings_memo.md` / `.pdf` — the writeup, with a technical appendix and references
- `calibrate.py` — calibrates the spending-variance parameters to the CMS PUFs (transitory
  SD from a two-way ACO+year fixed-effects panel over PY2022 to PY2024)
- `savings_bias_sim.py` — the Monte Carlo and the figure
- `test_claims.py` — a 14-check hard test that enforces every numeric claim
- `red_team.py` — an adversarial audit: reconstructs the CMS headline from per-ACO
  microdata, stress-tests the calibration across three years, and sweeps the one free
  parameter to bound the result
- `data/` — CMS MSSP Performance Year Financial and Quality Results Public Use Files
  (PY2022, PY2023, PY2024)
- `savings_bias_sim.png` — the figure

## Reproduce

```bash
pip install numpy pandas matplotlib
python3 calibrate.py        # variance calibration from the PUFs
python3 savings_bias_sim.py # runs the Monte Carlo, writes the figure
python3 test_claims.py      # 14/14 numeric checks
python3 red_team.py         # adversarial audit
```

Rebuild the PDF (needs pandoc and a LaTeX engine such as tectonic):

```bash
pandoc vbc_savings_memo.md -o vbc_savings_memo.pdf --pdf-engine=tectonic \
  -H _memo_preamble.tex -V geometry:margin=1in -V fontsize=11pt -V colorlinks=true
```

## Data and scope

Source: CMS Medicare Shared Savings Program, Performance Year Financial and Quality Results
Public Use Files, data.cms.gov (PY2024 figures from the updated re-run dated 2025-09-29).
These are U.S. government works in the public domain. The simulation is illustrative of the
mechanism, calibrated to the spending distribution but not a point estimate of MSSP's true
bias; the writeup states the limitations in full.
