"""Offline historical validation utilities. No network, trading, or credentials."""
import math
import random
import statistics

def finite(value):
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False

def context_screen(row, cost=0.04, min_n=50):
    """Conservative summary screen; not a backtest. All inputs from existing reports."""
    keys=("n","pnl_disc","pnl_val","pnl_res","pnl_ex_top1","pnl_ex_lottery","q_bh_matriz")
    if not all(finite(row.get(k)) for k in keys):
        return {"eligible":False,"reason":"missing"}
    n=float(row["n"])
    periods=[float(row[k]) for k in keys[1:4]]
    ex_top=float(row["pnl_ex_top1"])
    ex_lot=float(row["pnl_ex_lottery"])
    q=float(row["q_bh_matriz"])
    if cost<0 or not 0<=q<=1 or n<min_n:
        return {"eligible":False,"reason":"invalid_or_small"}
    cls=str(row.get("clase_A_J",""))
    if not cls.startswith(("B","C","E","G")):
        return {"eligible":False,"reason":"excluded_class"}
    if min(*periods,ex_top,ex_lot)<=0:
        return {"eligible":False,"reason":"nonpositive"}
    return {"eligible":True,"worst_period":min(periods),
            "worst_period_cost_lower_bound":min(periods)-n*cost,
            "separate_exclusion_cost_min":min(ex_top,ex_lot)-n*cost,
            "adjusted_q":q,"adjusted_pass":q<0.10}

def approval_gate(*, independent, verified_execution, reconciled, economic_ci_low, adjusted_p, stress_ev, solvent):
    """Explicit evidence gate; never authorizes or places real orders."""
    flags={"independent":independent is True,"verified_execution":verified_execution is True,
           "reconciled":reconciled is True,"positive_ci":finite(economic_ci_low) and economic_ci_low>0,
           "adjusted_test":finite(adjusted_p) and 0<=adjusted_p<0.05,
           "positive_stress":finite(stress_ev) and stress_ev>0,"solvent":solvent is True}
    return {"passes_research_gate":all(flags.values()),"checks":flags}

def circular_block_ci(values, block=12, reps=2000, seed=76):
    """Descriptive CI for mean round P&L; values include abstentions as zero."""
    a=list(map(float,values))
    if not a or not all(map(math.isfinite,a)) or not 1<=block<=len(a) or reps<100:
        raise ValueError("invalid sample")
    n=len(a); rng=random.Random(seed); sims=[]
    for _ in range(reps):
        out=[]
        while len(out)<n:
            start=rng.randrange(n)
            out.extend(a[(start+j)%n] for j in range(block))
        sims.append(statistics.fmean(out[:n]))
    sims.sort()
    return statistics.fmean(a),sims[int(.025*(reps-1))],sims[int(.975*(reps-1))]

def capital_path(rounds, initial=100.0, stake=2.0):
    """Diagnostic only: aggregated round P&L, no partial-fill or exact reservation replay."""
    balance=minimum=initial; first=None; peak=initial; dd=0.
    for i,(orders,pnl) in enumerate(rounds):
        if first is None and balance<orders*stake:
            first=i
        balance+=pnl; minimum=min(minimum,balance)
        peak=max(peak,balance); dd=max(dd,peak-balance)
    return {"end":balance,"minimum":minimum,"drawdown":dd,"first_insufficient_index":first}
