"""
Hard-test for the memo's quantitative claims. Each check has an explicit numeric
success criterion; the script exits non-zero if any check fails.

Three layers:
  A. Published-figure internal consistency -- do the CMS PY2024 numbers cited in
     the memo cohere with each other? (catches a mis-transcribed figure)
  B. Calibration fidelity -- do the simulation's spending parameters actually
     match a fresh variance decomposition of the MSSP PUFs?
  C. Identification properties -- does the simulation behave as the memo claims
     (mandatory recovers truth; voluntary biased up; comparison group worsens it)?

Run:  python3 test_claims.py
"""

import sys
import numpy as np
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
results = []   # (name, passed, detail)


def check(name, passed, detail):
    results.append((name, bool(passed), detail))


# ---------------------------------------------------------------------------
# A. Published CMS PY2024 figures cited in the memo (the numbers under test).
#    Source: CMS MSSP "Updated PY2024 Financial and Quality Results" fact sheet,
#    September 29, 2025 (primary; local copy in sources/). NOTE: these are the
#    UPDATED/re-run figures, which revised the original release upward.
NET_SAVINGS   = 2.5e9     # net savings to Medicare ("saved $2.5B relative to benchmarks")
PAYMENTS      = 4.1e9     # shared-savings payments earned by ACOs
ASSIGNED      = 10.3e6    # assigned beneficiaries
NET_PC        = 245.0     # net per-capita savings
GROSS_PC      = 651.0     # gross per-capita savings
LOWREV_PC     = 319.0     # low-revenue ACO net per-capita
HIGHREV_PC    = 180.0     # high-revenue ACO net per-capita

# A1: net per-capita x assigned beneficiaries should reproduce aggregate net savings
imp_net = NET_PC * ASSIGNED
check("A1 net_pc x assigned == net savings",
      0.95 <= imp_net / NET_SAVINGS <= 1.10,
      f"{NET_PC}*{ASSIGNED:.3g} = ${imp_net/1e9:.2f}B vs reported ${NET_SAVINGS/1e9:.2f}B "
      f"(ratio {imp_net/NET_SAVINGS:.3f})")

# A2: (gross_pc - net_pc) should equal per-capita payments (payments / assigned)
pc_payments = PAYMENTS / ASSIGNED
check("A2 (gross_pc - net_pc) == payments per capita",
      abs((GROSS_PC - NET_PC) - pc_payments) / pc_payments <= 0.05,
      f"gross-net = ${GROSS_PC-NET_PC:.0f} vs payments/benes = ${pc_payments:.0f} "
      f"(diff {100*abs((GROSS_PC-NET_PC)-pc_payments)/pc_payments:.1f}%)")

# A3: gross_pc x assigned, minus payments, should reproduce net savings
imp_net2 = GROSS_PC * ASSIGNED - PAYMENTS
check("A3 gross x benes - payments == net savings",
      0.92 <= imp_net2 / NET_SAVINGS <= 1.10,
      f"${imp_net2/1e9:.2f}B vs ${NET_SAVINGS/1e9:.2f}B (ratio {imp_net2/NET_SAVINGS:.3f})")

# A4: low-revenue per-capita savings exceed high-revenue (memo's directional claim)
check("A4 low-revenue net_pc > high-revenue net_pc",
      LOWREV_PC > HIGHREV_PC,
      f"low ${LOWREV_PC:.0f} vs high ${HIGHREV_PC:.0f}")

# ---------------------------------------------------------------------------
# B. Calibration fidelity: recompute parameters from the PUFs and compare to the
#    constants hard-coded in savings_bias_sim.py.
import savings_bias_sim as sim

COL = "Per_Capita_Exp_TOTAL_PY"
d22 = pd.read_csv(HERE / "data/PY2022_ACO_Results_PUF.csv", low_memory=False)
d23 = pd.read_csv(HERE / "data/PY2023_ACO_Results_PUF.csv", low_memory=False)
d24 = pd.read_csv(HERE / "data/PY2024_ACO_Results_PUF.csv", low_memory=False)
x24 = pd.to_numeric(d24[COL], errors="coerce").dropna()
mu_mean = x24.mean(); total_sd = x24.std()
# transitory SD via two-way (ACO + year) fixed-effects panel over PY2022-24
panel = (d22[["ACO_ID", COL]].rename(columns={COL: "y22"})
         .merge(d23[["ACO_ID", COL]].rename(columns={COL: "y23"}), on="ACO_ID")
         .merge(d24[["ACO_ID", COL]].rename(columns={COL: "y24"}), on="ACO_ID"))
for c in ["y22", "y23", "y24"]:
    panel[c] = pd.to_numeric(panel[c], errors="coerce")
panel = panel.dropna()
Y = panel[["y22", "y23", "y24"]].to_numpy(float); n, T = Y.shape; gm = Y.mean()
resid = Y - Y.mean(1, keepdims=True) - Y.mean(0, keepdims=True) + gm
sig_eps = np.sqrt((resid ** 2).sum() / ((n - 1) * (T - 1)))
sig_mu = np.sqrt(total_sd ** 2 - sig_eps ** 2)

check("B1 sim MU_MEAN matches PUF (+/- $25)",
      abs(sim.MU_MEAN - mu_mean) <= 25, f"sim {sim.MU_MEAN:.0f} vs PUF {mu_mean:.0f}")
check("B2 sim SIGMA_EPS matches two-way panel (+/- $15)",
      abs(sim.SIGMA_EPS - sig_eps) <= 15, f"sim {sim.SIGMA_EPS:.0f} vs panel {sig_eps:.0f}")
check("B3 sim SIGMA_MU matches PUF (+/- $25)",
      abs(sim.SIGMA_MU - sig_mu) <= 25, f"sim {sim.SIGMA_MU:.0f} vs PUF {sig_mu:.0f}")
check("B4 ACO counts as cited (476 cross-section, 372 panel)",
      len(x24) == 476 and n == 372,
      f"cross-section {len(x24)}, balanced panel {n}")
# B5: transitory is a small share of cross-ACO variance
eps_share = 100 * sig_eps ** 2 / total_sd ** 2
check("B5 transitory share of variance (1-4%)",
      1.0 <= eps_share <= 4.0, f"{eps_share:.1f}%")

# ---------------------------------------------------------------------------
# C. Identification properties of the simulation.
est = sim.run(reps=600, seed=4242)          # independent seed from the figure run
mean = est.mean(axis=0); mc_sd = est.std(axis=0) / np.sqrt(len(est))
bench, vol, matched, mand = mean
TAU = sim.TAU

# C1: mandatory (random) estimator is unbiased -- within 2 Monte-Carlo SE of tau
check("C1 mandatory recovers tau (within 2 MC-SE)",
      abs(mand - TAU) <= 2 * mc_sd[3] and abs(mand - TAU) <= 20,
      f"mandatory ${mand:.0f} vs tau ${TAU:.0f} (MC-SE ${mc_sd[3]:.1f})")

# C2: benchmark-relative is biased UP and the bias is materially large (>50% of tau)
check("C2 benchmark-relative biased upward by >50% of tau",
      bench > TAU * 1.5,
      f"benchmark-relative ${bench:.0f} = {100*bench/TAU:.0f}% of tau")

# C3: adding a (selected) comparison group does NOT fix it -- ordering claim
check("C3 ordering bench < voluntary < matched (comparison worsens bias)",
      bench < vol < matched,
      f"bench ${bench:.0f} < vol ${vol:.0f} < matched ${matched:.0f}")

# C4: every voluntary estimator overstates tau by at least 50%
check("C4 all voluntary estimators > 1.5x tau",
      min(bench, vol, matched) > 1.5 * TAU,
      f"min voluntary ${min(bench,vol,matched):.0f} vs 1.5*tau ${1.5*TAU:.0f}")

# C5: calibrated benchmark-relative bias is the same order as the real
#     gross-minus-net per-capita gap ($643-$241=$402): within a factor of 2.
real_gap = GROSS_PC - NET_PC
sim_bias = bench - TAU
check("C5 sim benchmark bias within 2x of real gross-net gap",
      0.5 <= sim_bias / real_gap <= 2.0,
      f"sim bias ${sim_bias:.0f} vs real gap ${real_gap:.0f} (ratio {sim_bias/real_gap:.2f})")

# ---------------------------------------------------------------------------
print(f"\n{'HARD-TEST: memo quantitative claims':<52}{'RESULT':>8}")
print("=" * 60)
n_pass = 0
for name, ok, detail in results:
    tag = "PASS" if ok else "FAIL"
    n_pass += ok
    print(f"{name:<52}{tag:>8}")
    print(f"    {detail}")
print("=" * 60)
print(f"{n_pass}/{len(results)} checks passed")
sys.exit(0 if n_pass == len(results) else 1)
