"""Domain-neutral CSV interface to the R10 exact-in-real-arithmetic frontier.

Measurement is nonnegative, gate is positive and half-open; contrast is A-B
in a common user-defined unit. Groups are fixed labels. No network access.
"""
from __future__ import annotations
import argparse, csv, json, math
from pathlib import Path
from frontier import Frontier

VERSION = "1.0.1"

def read_csv(path):
    with open(path,newline="",encoding="utf-8-sig") as f:
        r=csv.DictReader(f)
        if not r.fieldnames or not {"measurement","contrast"} <= set(r.fieldnames):
            raise ValueError("CSV requires measurement,contrast; group is optional")
        rows=[]
        for n,row in enumerate(r,2):
            try:
                a,b=float(row["measurement"]),float(row["contrast"])
                if not math.isfinite(a) or a<0 or not math.isfinite(b):raise ValueError()
            except (ValueError,TypeError):
                raise ValueError(f"Invalid numeric input at CSV line {n}") from None
            rows.append((a,b,(row.get("group") or "all").strip() or "all"))
    if not rows: raise ValueError("Empty CSV")
    return rows

def audit(rows, lower, upper, cap=.5, budget=2, reserve=.5, units="contrast units", error=.1, full_curve=False):
    """The requested advantage is reserve * abs(nominal mean).
    Results are expressed in the supplied contrast units; no implicit 100x scaling.
    For large K, the default curve samples 21 evenly spread integer budgets plus
    the requested effective budget. full_curve=True explicitly evaluates all K+1.
    """
    if not all(math.isfinite(x) for x in (lower,upper,cap,reserve,error)) or not 0<lower<upper or not 0<=error<=cap<1 or not 0<=reserve<=1 or type(budget)!=int or budget<0:
        raise ValueError("Require 0 < lower < upper; 0 <= error <= cap < 1; integer budget >=0; reserve in [0,1]")
    g=[r[0] for r in rows];d=[r[1] for r in rows];z=[r[2] for r in rows]
    fs=[Frontier(g,d,lower,upper,None,cap),Frontier(g,d,lower,upper,z,cap)]
    K=fs[0].K; effective=min(budget,K)
    t=abs(fs[0].nominal)*reserve
    bs=list(range(K+1)) if full_curve or K<=100 else sorted({effective,*(K*i//20 for i in range(21))})
    model=[]
    for label,f in zip(("global","group-preserving"),fs):
        pr=f.profile(error)
        checked=f.check_witness(error,effective,t)
        def cert(B):
            c=f.inverse(B,t)
            # The core's historical margin_pp is 100 * input-unit margin.
            c["margin"]=c.pop("margin_pp")/100
            if c["radius"] is not None:f.check_witness(c["witness_error"],B,t)
            c["status"]="censored_through_cap" if c["radius"] is None else "attained" if c["attained"] else "open_infimum"
            return c
        c=cert(effective)
        model.append({"model":label,"number_of_groups":f.ng,"minimum_swaps_at_error":pr.first(t),
                      "minimum_swaps_at_cap":f.profile(cap).first(t),"worst_margin_at_error":checked/K,
                      "certificate":c,"curve":[{"budget":b,**cert(b)} for b in bs]})
    return {"software":"Threshold Decision Robustness Frontier","version":VERSION,"measurement_gate":{"lower":lower,"upper":upper,"upper_excluded":True},"contrast_units":units,
            "nominal_count":K,"nominal_contrast":fs[0].nominal,"required_oriented_margin":t,"reserve_fraction":reserve,
            "requested_budget":budget,"effective_budget":effective,"evaluation_error":error,"cap":cap,"curve_complete":len(bs)==K+1,"models":model,
            "interpretation":"Conditional, deterministic support audit; not calibration, statistical inference or physical fault diagnosis."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv",type=Path);p.add_argument("--lower",type=float,required=True);p.add_argument("--upper",type=float,required=True)
    p.add_argument("--cap",type=float,default=.5);p.add_argument("--error",type=float,default=.1);p.add_argument("--budget",type=int,default=2)
    p.add_argument("--reserve",type=float,default=.5);p.add_argument("--units",default="contrast units");p.add_argument("--full-curve",action="store_true")
    p.add_argument("--out",type=Path)
    a=p.parse_args()
    try:
        r=audit(read_csv(a.csv),a.lower,a.upper,a.cap,a.budget,a.reserve,a.units,a.error,a.full_curve)
        s=json.dumps(r,indent=2,allow_nan=False)
        if a.out:a.out.write_text(s+"\n",encoding="utf-8")
        else:print(s)
    except (ValueError,AssertionError,ArithmeticError) as e:p.error(str(e) or "Numerical witness ambiguity; increase precision offline.")

if __name__=="__main__":main()
