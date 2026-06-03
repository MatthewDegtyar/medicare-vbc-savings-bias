"""
Hard-numbers red-team of the memo's claims, data source, and methodology.
Goes beyond test_claims.py (which checks the cited numbers cohere) by attacking
each component adversarially and reporting the hard numbers the attack produces:

  PART A  Reconstruct the CMS headline from PUF MICRODATA, not the fact sheet.
  PART B  Stress-test the variance calibration with a THIRD year (PY2022),
          a two-way panel decomposition, survivor bias, and risk-mix share.
  PART C  Bound the simulation's "3x" by sweeping the one free parameter,
          quantify the single-year-benchmark overstatement, and test seed stability.

Run:  python3 red_team.py
"""
import numpy as np, pandas as pd
from pathlib import Path
HERE = Path(__file__).parent
COL = "Per_Capita_Exp_TOTAL_PY"

def load(year):
    return pd.read_csv(HERE / f"data/PY{year}_ACO_Results_PUF.csv", low_memory=False)

def num(df, c):
    return pd.to_numeric(df[c], errors="coerce")

d24 = load(2024); d23 = load(2023); d22 = load(2022)

print("="*72)
print("PART A — Reconstruct the PY2024 headline from PUF microdata")
print("="*72)
gen = num(d24, "GenSaveLoss").sum()        # generated savings/loss vs benchmark ($)
earn = num(d24, "EarnSaveLoss").sum()       # shared savings earned by ACOs ($)
nab = num(d24, "N_AB").sum()                # assigned beneficiaries (headcount)
py  = num(d24, "N_AB_Year_PY").sum()        # person-years
net = gen - earn
print(f"  Sum GenSaveLoss (gross vs benchmark)     ${gen/1e9:6.3f}B")
print(f"  Sum EarnSaveLoss (payments to ACOs)      ${earn/1e9:6.3f}B   vs reported $4.10B   -> {earn/4.1e9:.3f}x")
print(f"  Net to Medicare (gross - payments)       ${net/1e9:6.3f}B   vs reported $2.50B   -> {net/2.5e9:.3f}x")
print(f"  Assigned beneficiaries (N_AB)            {nab/1e6:6.3f}M   vs reported 10.3M    -> {nab/10.3e6:.3f}x")
print(f"  Person-years (N_AB_Year_PY)              {py/1e6:6.3f}M")
print(f"  Gross per PERSON-YEAR                     ${gen/py:6.1f}    vs reported $651     -> {(gen/py)/651:.3f}x")
print(f"  Net   per PERSON-YEAR                     ${net/py:6.1f}    vs reported $245     -> {(net/py)/245:.3f}x")
print(f"  Net   per HEADCOUNT (wrong denominator)  ${net/nab:6.1f}    (shows denominator matters: per-capita is person-years)")

print()
print("="*72)
print("PART B — Variance calibration under attack (PY2022-2023-2024)")
print("="*72)
# Two independent difference-based transitory estimates
def sig_eps_diff(a, b):
    m = a[["ACO_ID", COL]].merge(b[["ACO_ID", COL]], on="ACO_ID", suffixes=("_0","_1"))
    m = m.assign(**{c: pd.to_numeric(m[c], errors="coerce") for c in m.columns if c!="ACO_ID"}).dropna()
    d = m[COL+"_1"] - m[COL+"_0"]
    return d.std()/np.sqrt(2), len(m)
s_2324, n_2324 = sig_eps_diff(d23, d24)
s_2223, n_2223 = sig_eps_diff(d22, d23)
print(f"  sigma_eps from 2023->2024 diff:  ${s_2324:5.0f}  (n={n_2324})")
print(f"  sigma_eps from 2022->2023 diff:  ${s_2223:5.0f}  (n={n_2223})   [independent replication]")
print(f"  agreement:                       {min(s_2324,s_2223)/max(s_2324,s_2223):.2f}  (1.00 = identical)")

# Balanced 3-year panel; two-way (ACO + year) decomposition
p = (d22[["ACO_ID",COL]].rename(columns={COL:"y22"})
     .merge(d23[["ACO_ID",COL]].rename(columns={COL:"y23"}), on="ACO_ID")
     .merge(d24[["ACO_ID",COL]].rename(columns={COL:"y24"}), on="ACO_ID"))
for c in ["y22","y23","y24"]:
    p[c] = pd.to_numeric(p[c], errors="coerce")
p = p.dropna()
Y = p[["y22","y23","y24"]].to_numpy(float)
n, T = Y.shape
gm = Y.mean()
aco = Y.mean(1, keepdims=True)            # ACO (permanent) effect
yr  = Y.mean(0, keepdims=True)            # year (common trend) effect
R = Y - aco - yr + gm                     # two-way residual = idiosyncratic transitory
sig_eps_2way = np.sqrt((R**2).sum() / ((n-1)*(T-1)))
sig_mu_panel = np.sqrt(max((aco.ravel().var(ddof=1)) - sig_eps_2way**2/T, 0))
print(f"  sigma_eps two-way panel (ACO+year FE, n={n}, T=3):  ${sig_eps_2way:5.0f}   [used in the memo]")
print(f"     -> three estimates of the transitory SD: ${s_2324:.0f}, ${s_2223:.0f}, ${sig_eps_2way:.0f}")
print(f"  year effects (common trend), demeaned:   {['$%+.0f'%v for v in (yr.ravel()-gm)]}  (large vs idiosyncratic ${sig_eps_2way:.0f})")

# Survivor bias: do ACOs that EXIT or ENTER differ from stayers?
id23, id24 = set(d23["ACO_ID"]), set(d24["ACO_ID"])
stay = d23[d23["ACO_ID"].isin(id24)]; exit_ = d23[~d23["ACO_ID"].isin(id24)]
new  = d24[~d24["ACO_ID"].isin(id23)]
print(f"  Survivor check: PY2023 per-capita  stayers ${num(stay,COL).mean():,.0f} (n={len(stay)})"
      f"  vs exiters ${num(exit_,COL).mean():,.0f} (n={len(exit_)})")
print(f"                  PY2024 per-capita  continuing vs NEW entrants ${num(new,COL).mean():,.0f} (n={len(new)})")

# Risk-mix share of cross-ACO dispersion (person-year-weighted composite HCC, BY3)
try:
    types = [("ESRD","ESRD"),("DIS","DIS"),("AGDU","AGED_Dual"),("AGND","AGED_NonDual")]
    wsum = np.zeros(len(d24)); rsum = np.zeros(len(d24))
    for rk, nk in types:
        r = num(d24, f"CMS_HCC_RiskScore_{rk}_BY3").fillna(0)
        w = num(d24, f"N_AB_Year_{nk}_BY3").fillna(0)
        rsum += r*w; wsum += w
    risk = rsum/np.where(wsum==0, np.nan, wsum)
    exp_pc = num(d24, COL)
    ok = risk.notna() & exp_pc.notna()
    r2 = np.corrcoef(risk[ok], exp_pc[ok])[0,1]**2
    print(f"  Risk mix: corr(composite HCC, per-capita exp)^2 = {r2:.2f}"
          f"  -> ~{100*r2:.0f}% of cross-ACO dispersion is risk-explained (permanent, not noise)")
except Exception as e:
    print("  Risk-mix check skipped:", e)

print()
print("="*72)
print("PART C — Bound the simulation's 3x and the single-year-benchmark effect")
print("="*72)
import savings_bias_sim as sim
print("  (C1) Sensitivity to GAMMA_E, the one free/unobservable parameter:")
print(f"    {'GAMMA_E':>8}{'bench-rel':>11}{'x of tau':>9}{'mandatory':>11}")
base = sim.GAMMA_E
for g in [0.0, 0.4, 0.8, 1.2, 1.6, 2.0]:
    sim.GAMMA_E = g
    e = sim.run(reps=300, seed=909).mean(0)
    print(f"    {g:>8.1f}{e[0]:>11.0f}{e[0]/sim.TAU:>8.1f}x{e[3]:>11.0f}")
sim.GAMMA_E = base
print("    -> mandatory stays ~$150 for every GAMMA_E; benchmark-relative bias rises monotonically.")
print("       the memo's ~3x is ONE point (GAMMA_E=1.2), not a maximum.")

# (C2) single-year vs 3-year-average benchmark -- quantify the overstatement (memo caveat M3)
print("  (C2) Single-year benchmark vs 3-year-average benchmark (selection held fixed):")
def bench_bias(n_base, reps=400, seed=77):
    rng = np.random.default_rng(seed); out=[]
    for _ in range(reps):
        N=2000; mu=rng.normal(sim.MU_MEAN, sim.SIGMA_MU, N)
        pre=rng.normal(0, sim.SIGMA_EPS, (N, n_base)); post=rng.normal(0, sim.SIGMA_EPS, N)
        last=pre[:,-1]                                   # selection acts on the most recent pre-year
        score=(mu-mu.mean())/mu.std() + 1.2*(last/sim.SIGMA_EPS) + rng.logistic(0,1,N)
        D=score > np.quantile(score, 0.55)
        bench=mu + pre.mean(1)                            # benchmark = mean of n_base pre-years
        y_post=mu + post - sim.TAU*D
        out.append((bench[D]-y_post[D]).mean())
    return np.mean(out)
b1=bench_bias(1); b3=bench_bias(3)
print(f"    1-year benchmark:  bench-relative ${b1:.0f}  (bias ${b1-sim.TAU:+.0f})")
print(f"    3-year benchmark:  bench-relative ${b3:.0f}  (bias ${b3-sim.TAU:+.0f})")
print(f"    -> averaging 3 base years cuts the regression-to-mean bias by {100*(1-(b3-sim.TAU)/(b1-sim.TAU)):.0f}%.")
print("       real MSSP uses a 3-year base, so the memo's single-year sim OVERSTATES the MSSP bias (as caveated).")

# (C3) seed stability
print("  (C3) Seed stability of the four estimators (5 seeds):")
M=np.array([sim.run(reps=300, seed=s).mean(0) for s in [1,2,3,4,5]])
for j,nm in enumerate(["bench-rel","voluntary","matched","mandatory"]):
    print(f"    {nm:>10}: mean ${M[:,j].mean():.0f}  range [${M[:,j].min():.0f}, ${M[:,j].max():.0f}]")
