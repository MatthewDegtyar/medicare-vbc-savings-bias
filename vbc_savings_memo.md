---
title: "Benchmark-Relative Savings Are Not Trust Fund Savings"
subtitle: "Selection and the evaluability of Medicare value-based care models"
date: "June 1, 2026"
---

## Summary

In September 2025, CMS reported that Accountable Care Organizations (ACOs) in the
Medicare Shared Savings Program (MSSP) generated about **\$2.5 billion in net
savings to Medicare** in 2024, the program's largest reported result to date.
That figure is not in dispute. But it answers a narrower question than it is
often read to answer, and the gap between the two questions is the central
methodological problem in evaluating Medicare value-based care.

The reported savings are measured *relative to administrative benchmarks*, not
against a counterfactual of what Medicare would have spent absent the program.
Participation in MSSP, like most of the Innovation Center's (CMMI)
portfolio, is voluntary, so the organizations that join, and the providers who
stay, are not a random sample of the delivery system. Self-selection, benchmark
construction, and regression to the mean together bias benchmark-relative savings
*upward* relative to net savings to the Trust Fund. That is consistent with the
aggregate record: CBO estimated CMMI *increased* net federal spending by about
\$5.4 billion over 2011–2020, and GAO found that of roughly 70 models tested
through 2024, only four were expanded nationally.

## What the headline figures measure

In 2024, 476 MSSP ACOs covered about 10.3 million *assigned* beneficiaries
(the count used for financial reconciliation, smaller than the roughly 11 million
people the ACOs serve), producing
roughly \$2.5 billion in net savings and \$4.1 billion in shared-savings payments
to ACOs. (CMS's own phrasing, that Medicare "saved \$2.5 billion relative to
benchmarks," already signals the issue this memo turns on.) Two distinctions
matter. *Gross versus net of payments* is handled correctly: the \$2.5 billion
already nets out the \$4.1 billion paid to ACOs.
The unaddressed distinction is *benchmark-relative versus counterfactual*. Both
figures are computed against each ACO's benchmark, a target built largely from
its own historical spending, blended with regional trends. The benchmark is an
administrative construct, not an estimate of what the population would otherwise
have cost. When the two diverge, "savings against benchmark" and "savings to
Medicare" diverge with them.

## Why the bias points up

Three mechanisms push the same direction.

**Selection on expected performance.** Organizations choose whether to enter and
when to exit, including mid-arrangement when a year trends unfavorably. Those
expecting to beat their benchmark are likelier to join and stay. The surviving
sample is selected toward favorable results, so an average computed over
survivors is not an unbiased program effect. The wide gap between low-revenue
(physician-led) and high-revenue (hospital-led) ACOs, roughly \$319 versus \$180
in net per-capita savings in 2024, is partly real and partly a selection
artifact, and the reported figures cannot separate the two.

**The benchmark ratchet.** Benchmarks rebase toward an ACO's own recent
spending, so success in one period lowers the target in the next. This erodes the
measured savings of sustained performers and mixes ACOs at different points in
their rebasing cycle; the choice of regional trend factor is itself a modeling
decision that moves the headline number.

**Regression to the mean.** Populations often enter value-based arrangements
after a period of unusually high spending. Mechanical reversion in the following
period appears, against a benchmark built on the high base year, as program
"savings," absorbing noise as signal whenever no comparison group experiences
the same reversion.

None of this implies the program is ineffective; it implies the
benchmark-relative figure is a biased estimate of the causal effect, biased
toward overstatement. Consistent with that, the broader evaluation literature,
which estimates savings against matched comparison groups rather than benchmarks,
tends to report more modest, and sometimes statistically insignificant, net
savings than the program's accounting figures.
Strong results at the model level and net cost at the portfolio level are not a
contradiction; they are what one expects when accounting and causal evaluation
answer different questions.

## Why mandatory design helps: TEAM

A credible evaluation must reconstruct the missing counterfactual, and voluntary
participation makes that fragile: matched comparisons adjust for *observed*
differences, but selection here operates on *expected future performance*, which
the analyst does not observe, and non-random dropout contaminates even an
intent-to-treat frame.

The **Transforming Episode Accountability Model (TEAM)**, launched January 1,
2026, changes the problem at its root. Roughly 741 hospitals across 188
Core-Based Statistical Areas are *required* to bear accountability for five
surgical episodes through 30 days post-discharge. Because hospitals in selected
markets cannot opt out, the participation-selection margin is closed. This is
what made TEAM's mandatory predecessor, Comprehensive Care for Joint Replacement
(CJR), one of the few value-based models with an *experimental* causal estimate:
CJR randomly assigned participation at the metropolitan-area level (67 markets,
about 800 hospitals) to mandatory bundled payment, so its evaluation could
compare outcomes against randomized control markets rather than self-selected
ones. TEAM extends that logic: its participating markets were drawn by stratified
randomization, and CMS's evaluation design explicitly applies "methods
appropriate to the analysis of stratified randomized experiments." Because
assignment is randomized across markets rather than chosen by hospitals, the
estimated effect is for the *full* hospital population in those markets, the
quantity voluntary-model figures cannot deliver.

## Implications and limitations

For evaluations meant to inform Trust Fund decisions rather than program
accounting: report counterfactual savings as the primary estimate, with the
benchmark-relative figure shown alongside and the gap explained; treat selection
and attrition as first-order, matching comparison groups on pre-period *trends*
rather than levels alone (a comparison group that is itself selected can worsen
the bias, as the appendix shows), and using the assignment mechanism directly for
mandatory models; and state plainly what can and cannot be identified.

What is at issue is *what published figures measure*, not the estimation of
program effects; none of the above shows that MSSP fails to save money on a
causal basis. The direction of the net causal effect remains contested and
varies by model, track, and period, and the magnitude of each bias in a given
year is an empirical question that the published figures do not resolve. The CJR
comparison is a design precedent, not a prediction about TEAM's results.

\newpage

## Appendix: A simulation of the bias

To make the mechanism concrete, consider a synthetic system of 2,000 ACOs
observed over two periods, with a *known* causal effect of \$150 in saved
spending per beneficiary. Each ACO's spending is a permanent level plus an
independent, mean-zero transitory shock, with the dispersion of each component
**calibrated to the real MSSP per-capita expenditure distribution**: a mean of
\$13,283, a permanent across-ACO standard deviation of \$3,871, and a transitory
standard deviation of \$651, the latter from a two-way (ACO and year)
fixed-effects decomposition of `Per_Capita_Exp_TOTAL_PY` across the PY2022–PY2024
ACO public-use files (476 ACOs in cross-section; 372 in the balanced three-year
panel). Participation is voluntary and selected on both
an observable characteristic and a favorable (high) pre-period shock, the
regression-to-the-mean driver, since an ACO that enters after a high year faces a
benchmark built on that year. Four estimators, averaged over 500 replications:

| Estimator | Mean estimate | Bias | % of true |
|---|---:|---:|---:|
| (a) Benchmark-relative | \$446 | +\$296 | 297% |
| (b) Voluntary DiD (all non-participants) | \$689 | +\$539 | 459% |
| (c) Matched DiD (observable only) | \$761 | +\$611 | 507% |
| (d) Mandatory DiD (random assignment) | \$149 | −\$1 | 100% |

Estimator (a), the program's accounting measure, overstates the true effect by
about 3×, landing at \$446, a bias of \$296 that is, reassuringly, of the same
order as the real-world gap between MSSP's reported gross (\$651) and net (\$245)
per-capita savings. This is the regression-to-mean inflation described above:
participants were selected on a high pre-period shock that mechanically reverts.
Estimators (b) and
(c) show that adding a comparison group does not fix this and here makes it
worse: the non-participants are themselves selected, on *low* pre-period shocks,
so they revert *upward* and form a counterfactual that exaggerates the
participants' apparent decline. Matching on the observable (c) removes the
permanent-level difference but not the transitory selection, so the bias
survives. Only (d), where participation is assigned independently of the
transitory shock (the mandatory-model case), recovers the true effect.

![Sampling distributions over 500 replications. Only the mandatory (random-assignment) estimator is centered on the true \$150 effect; the voluntary estimators are biased upward, and adding a comparison group shifts the estimate further from the truth, not toward it.](savings_bias_sim.png)

The lesson is narrow but consequential: the validity of a voluntary-model
comparison rests on the comparison group sharing the participants' transitory
dynamics, which is why parallel pre-period trends across multiple baseline years
must be verified rather than assumed, and why an assignment mechanism exogenous
to those dynamics, as in TEAM, is worth so much. The spending distribution is
calibrated to MSSP data, but two inputs are assumed, not estimated: the true
effect, and the strength with which ACOs sort on the transitory shock, which is
unobservable by construction and is exactly what an evaluation cannot see. The
transitory standard deviation is itself uncertain, ranging from roughly \$560 to
\$740 across adjacent year-pairs; the simulation uses the three-year panel
estimate (\$651), near the middle of that range, and a larger transitory shock
would only widen the bias. The model also abstracts from risk adjustment, multi-year
rebasing, and attrition, so it identifies the direction and rough scale of the
bias, not its precise size.

\newpage

## References

1. Centers for Medicare & Medicaid Services. *Medicare Shared Savings Program
   Performance Year 2024 Financial and Quality Results* (fact sheet and press
   release). September 2025.
2. Centers for Medicare & Medicaid Services. *Medicare Shared Savings Program
   Continues to Deliver Meaningful Savings and High-Quality Health Care* (PY2023
   results; \$2.1 billion net savings). Press release.
3. Centers for Medicare & Medicaid Services. *Shared Savings Program Performance
   Year Financial and Quality Results Public Use Files*, PY2023 and PY2024.
   data.cms.gov. (Source for the variance-calibration in the appendix.)
4. Congressional Budget Office. *Federal Budgetary Effects of the Activities of
   the Center for Medicare & Medicaid Innovation.* September 2023.
5. U.S. Government Accountability Office. Review of CMS Innovation Center model
   testing, 2011–2024 (70 models tested; four expanded nationally). 2025.
6. CMS Innovation Center. *Transforming Episode Accountability Model (TEAM)*
   fact sheet. (Mandatory; January 1, 2026 – December 31, 2030; ~741 hospitals,
   188 Core-Based Statistical Areas; five surgical episodes.)
7. Finkelstein A, Ji Y, Mahoney N, Skinner J. *Mandatory Medicare bundled payment
   for lower-extremity joint replacement* (Comprehensive Care for Joint
   Replacement; metropolitan-area randomization, 67 markets). AEA RCT Registry
   trial #2521.
