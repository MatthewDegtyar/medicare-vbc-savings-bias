"""
Calibrate the simulation's spending-variance parameters to the real distribution
of MSSP ACO per-capita expenditures.

Source: CMS Medicare Shared Savings Program, Performance Year Financial and
Quality Results Public Use Files, PY2022, PY2023, PY2024 (data.cms.gov; PY2024
file re-run dated 2025-09-25). Variable: Per_Capita_Exp_TOTAL_PY (total Parts
A/B per-capita expenditure for assigned beneficiaries in the performance year).

Variance decomposition. Treat each ACO's per-capita spending as a permanent
component (mu_i) plus a mean-zero transitory shock (eps_it), with a common annual
trend:
    spending_it = mu_i + year_t + eps_it
The transitory SD is estimated from a balanced three-year panel by a TWO-WAY
(ACO + year) fixed-effects decomposition: removing both the ACO mean and the year
mean leaves the idiosyncratic residual, whose variance estimates Var(eps). This
is more rigorous than a single year-over-year difference because it uses three
years and removes the common trend explicitly. Two single-difference estimates
are also reported for transparency. The permanent SD is then recovered from the
PY2024 cross-section: sigma_mu = sqrt(totalVar - epsVar).
"""

import numpy as np
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
COL = "Per_Capita_Exp_TOTAL_PY"


def load(year):
    return pd.read_csv(HERE / f"data/PY{year}_ACO_Results_PUF.csv", low_memory=False)


def num(df, c):
    return pd.to_numeric(df[c], errors="coerce")


d22, d23, d24 = load(2022), load(2023), load(2024)

# Cross-section (PY2024): mean and total dispersion
x24 = num(d24, COL).dropna()
mu_mean = x24.mean()
total_sd = x24.std()

# Single-difference transitory estimates (transparency)
def sig_diff(a, b):
    m = a[["ACO_ID", COL]].merge(b[["ACO_ID", COL]], on="ACO_ID", suffixes=("_0", "_1"))
    m = m.assign(**{c: num(m, c) for c in m.columns if c != "ACO_ID"}).dropna()
    return (m[COL + "_1"] - m[COL + "_0"]).std() / np.sqrt(2), len(m)

s_2324, n_2324 = sig_diff(d23, d24)
s_2223, n_2223 = sig_diff(d22, d23)

# Two-way (ACO + year) fixed-effects panel estimate of the transitory SD
panel = (d22[["ACO_ID", COL]].rename(columns={COL: "y22"})
         .merge(d23[["ACO_ID", COL]].rename(columns={COL: "y23"}), on="ACO_ID")
         .merge(d24[["ACO_ID", COL]].rename(columns={COL: "y24"}), on="ACO_ID"))
for c in ["y22", "y23", "y24"]:
    panel[c] = num(panel, c)
panel = panel.dropna()
Y = panel[["y22", "y23", "y24"]].to_numpy(float)
n, T = Y.shape
gm = Y.mean()
resid = Y - Y.mean(1, keepdims=True) - Y.mean(0, keepdims=True) + gm
sigma_eps = np.sqrt((resid ** 2).sum() / ((n - 1) * (T - 1)))   # PRIMARY estimate
sigma_mu = np.sqrt(max(total_sd ** 2 - sigma_eps ** 2, 0.0))

print(f"ACOs (PY2024 cross-section): {len(x24)}")
print(f"ACOs in balanced 3-year panel: {n}")
print(f"  mean per-capita spend            MU_MEAN   = {mu_mean:8.0f}")
print(f"  cross-ACO sd (total)                        = {total_sd:8.0f}")
print(f"  transitory sd, 2023->2024 diff              = {s_2324:8.0f}  (n={n_2324})")
print(f"  transitory sd, 2022->2023 diff              = {s_2223:8.0f}  (n={n_2223})")
print(f"  transitory sd, two-way panel     SIGMA_EPS = {sigma_eps:8.0f}  <- used")
print(f"  permanent sd                     SIGMA_MU  = {sigma_mu:8.0f}")
print(f"  transitory share of cross-ACO variance      = {100*sigma_eps**2/total_sd**2:7.1f}%")
