"""
Monte Carlo demonstration of why benchmark-relative savings overstate the
causal effect in voluntary Medicare value-based care models, and why mandatory
(geographic) assignment recovers it.

Data-generating process (per ACO i, two periods):
    spending_it = mu_i + eps_it - tau * D_i * 1{t = post}
    mu_i   ~ permanent across-ACO spending level (with observable proxy z_i)
    eps_it ~ transitory, mean-zero, independent across periods  -> reverts to mean
    tau    = TRUE causal savings per beneficiary (the estimand)

Voluntary participation D_i is selected on (a) an observable characteristic z_i
that a matched comparison can adjust for, and (b) the favorable transitory shock
eps_pre,i -- i.e. ACOs enter after a high-spending year expecting to beat a
benchmark built on that year. Mechanism (b) is the regression-to-the-mean driver
and is NOT removed by matching on observables.

Four estimators are compared against the known tau:
    (a) Benchmark-relative   : benchmark = pre-period spending; savings among participants
    (b) Voluntary DiD        : all non-participants as the comparison group
    (c) Matched DiD          : DiD within deciles of the observable z (ATT-weighted)
    (d) Mandatory DiD        : participation assigned at random, independent of eps_pre and z
"""

import numpy as np
import pandas as pd

rng = np.random.default_rng(20260601)

# Spending-distribution parameters are CALIBRATED to the real MSSP ACO per-capita
# expenditure distribution; see calibrate.py (CMS PY2022-24 Financial & Quality
# Results PUFs, variable Per_Capita_Exp_TOTAL_PY; transitory SD from a two-way
# ACO+year fixed-effects panel decomposition over the 372-ACO balanced panel).
N         = 2000      # ACOs per replication
R         = 500       # Monte Carlo replications
TAU       = 150.0     # TRUE causal savings, $ per beneficiary per year (the estimand)
MU_MEAN   = 13283.0   # mean per-capita PY spend            [calibrated]
SIGMA_MU  = 3871.0    # permanent across-ACO dispersion     [calibrated]
SIGMA_EPS = 651.0     # transitory shock sd (two-way panel) [calibrated]
GAMMA_Z   = 1.0       # weight on observable propensity in selection (matchable)
GAMMA_E   = 1.2       # weight on transitory shock in selection (regression-to-mean; NOT matchable)
PART_RATE = 0.45      # target participation share


def matched_did(y_pre, y_post, D, z, n_strata=10):
    """ATT-weighted difference-in-differences within strata of the observable z."""
    strata = pd.qcut(z, n_strata, labels=False)
    num = den = 0.0
    for s in range(n_strata):
        m = strata == s
        t = m & (D == 1)
        c = m & (D == 0)
        if t.sum() > 0 and c.sum() > 0:
            d = (y_post[t] - y_pre[t]).mean() - (y_post[c] - y_pre[c]).mean()
            num += t.sum() * (-d)   # -d so positive = savings; ATT weights
            den += t.sum()
    return num / den


def one_rep():
    mu = rng.normal(MU_MEAN, SIGMA_MU, N)            # permanent level
    z = (mu - mu.mean()) / mu.std()                  # observable proxy for the permanent level
    eps_pre = rng.normal(0, SIGMA_EPS, N)
    eps_post = rng.normal(0, SIGMA_EPS, N)           # independent -> reverts to mean
    y_pre = mu + eps_pre

    # voluntary selection on observable z AND favorable transitory shock
    score = GAMMA_Z * z + GAMMA_E * (eps_pre / SIGMA_EPS) + rng.logistic(0, 1, N)
    D = (score > np.quantile(score, 1 - PART_RATE)).astype(int)
    y_post = mu + eps_post - TAU * D

    # (a) benchmark-relative savings among participants (common trend factor = 0)
    bench_rel = (y_pre[D == 1] - y_post[D == 1]).mean()

    # (b) voluntary DiD, all non-participants as comparison
    did_vol = -((y_post[D == 1] - y_pre[D == 1]).mean()
                - (y_post[D == 0] - y_pre[D == 0]).mean())

    # (c) matched DiD on observable z
    did_match = matched_did(y_pre, y_post, D, z)

    # (d) mandatory: random assignment independent of eps_pre and z
    Dm = (rng.random(N) < D.mean()).astype(int)
    y_post_m = mu + eps_post - TAU * Dm
    did_mand = -((y_post_m[Dm == 1] - y_pre[Dm == 1]).mean()
                 - (y_post_m[Dm == 0] - y_pre[Dm == 0]).mean())

    return bench_rel, did_vol, did_match, did_mand


NAMES = ["(a) Benchmark-relative", "(b) Voluntary DiD",
         "(c) Matched DiD (obs. z)", "(d) Mandatory DiD (random)"]


def run(reps=R, seed=20260601):
    """Return an (reps x 4) array of estimates. Used by main and by test_claims.py."""
    global rng
    rng = np.random.default_rng(seed)
    return np.array([one_rep() for _ in range(reps)])


if __name__ == "__main__":
    est = run()
    print(f"True causal savings tau = ${TAU:.0f} per beneficiary "
          f"|  N={N} ACOs, R={R} replications\n")
    print(f"{'Estimator':<28}{'Mean est.':>11}{'Bias':>10}{'% of true':>11}{'MC sd':>9}")
    print("-" * 69)
    for j, nm in enumerate(NAMES):
        m = est[:, j].mean()
        print(f"{nm:<28}{m:>10.0f}{m - TAU:>10.0f}{100*m/TAU:>10.0f}%{est[:, j].std():>9.0f}")

    # ---- figure: sampling distributions of the four estimators ----
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    colors = ["#c44e52", "#dd8452", "#8c8c8c", "#4c72b0"]
    for j, (nm, col) in enumerate(zip(NAMES, colors)):
        ax.hist(est[:, j], bins=30, alpha=0.6, color=col, label=nm)
    ax.axvline(TAU, color="black", lw=1.6, ls="--")
    ax.text(TAU + 8, ax.get_ylim()[1] * 0.97, f"true effect = ${TAU:.0f}",
            fontsize=8.5, va="top")
    ax.set_xlabel("Estimated per-beneficiary savings ($)")
    ax.set_ylabel("Replications")
    ax.legend(frameon=False, fontsize=8, ncol=4, loc="upper center",
              bbox_to_anchor=(0.5, -0.17), handlelength=1.2, columnspacing=1.4)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig("savings_bias_sim.png", dpi=150, bbox_inches="tight")
    print("\nfigure written to savings_bias_sim.png")
