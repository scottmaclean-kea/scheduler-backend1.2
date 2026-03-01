from typing import Dict, List, Tuple
from ortools.sat.python import cp_model
from .models import GenerateRequest, Assignment

def solve(req: GenerateRequest) -> Tuple[List[Assignment], int, Dict]:
    model = cp_model.CpModel()

    prefs = req.preferences
    R = req.requirements
    W = req.rules

    physicians = [p.id for p in prefs]
    pid_to_pref = {p.id: p for p in prefs}

    days = R.days
    weekend_set = set(R.weekend_days)
    blocks = ["A", "B"]
    shift_types = ["0600", "2400"]

    x: Dict[Tuple[str,str,str,str], cp_model.IntVar] = {}
    for p in physicians:
        for d in days:
            cell = pid_to_pref[p].availability.get(d)
            for b in blocks:
                available_block = True if cell is None else (cell.A if b == "A" else cell.B)
                for s in shift_types:
                    v = model.NewBoolVar(f"x_{p}_{d}_{b}_{s}")
                    if not available_block:
                        model.Add(v == 0)
                    x[(p,d,b,s)] = v

    penalties = []

    # Coverage (allow shortfall with penalty)
    for d in days:
        for b in blocks:
            for s in shift_types:
                req_cov = R.coverage.per_block[b][s]
                assigned = sum(x[(p,d,b,s)] for p in physicians)
                short = model.NewIntVar(0, req_cov, f"short_{d}_{b}_{s}")
                model.Add(assigned + short == req_cov)
                penalties.append(W.w_unfilled_coverage * short)

    # Cannot work both shift types in same block
    for p in physicians:
        for d in days:
            for b in blocks:
                model.Add(sum(x[(p,d,b,s)] for s in shift_types) <= 1)

    def count_total(p: str):
        return sum(x[(p,d,b,s)] for d in days for b in blocks for s in shift_types)

    def count_by_type(p: str, st: str):
        return sum(x[(p,d,b,s)] for d in days for b in blocks for s in shift_types if s == st)

    def count_weekends(p: str):
        return sum(x[(p,d,b,s)] for d in days if d in weekend_set for b in blocks for s in shift_types)

    total_shifts_vars = {}
    for p in physicians:
        total = model.NewIntVar(0, len(days)*len(blocks), f"total_{p}")
        model.Add(total == count_total(p))
        total_shifts_vars[p] = total

        pref = pid_to_pref[p]
        # Hard min/max
        model.Add(total >= pref.min_shifts)
        model.Add(total <= pref.max_shifts)

        # Soft pull toward requested total
        dev = model.NewIntVar(0, len(days)*len(blocks), f"dev_req_{p}")
        model.AddAbsEquality(dev, total - pref.requested_shifts)
        penalties.append(W.w_shift_count_deviation * dev)

        # Soft pull toward shift-type targets
        for st, target, weight in [("0600", pref.requested_0600, W.w_0600_deviation),
                                  ("2400", pref.requested_2400, W.w_2400_deviation)]:
            c = model.NewIntVar(0, len(days)*len(blocks), f"count_{st}_{p}")
            model.Add(c == count_by_type(p, st))
            devst = model.NewIntVar(0, len(days)*len(blocks), f"dev_{st}_{p}")
            model.AddAbsEquality(devst, c - target)
            penalties.append(weight * devst)

    # Weekend proportional fairness
    if W.proportional_weekends and len(weekend_set) > 0:
        total_weekend_slots = sum(R.coverage.per_block[b][s] for b in blocks for s in shift_types) * len(weekend_set)
        total_requested = sum(p.requested_shifts for p in prefs) or 1

        for p in physicians:
            pref = pid_to_pref[p]
            wk = model.NewIntVar(0, total_weekend_slots, f"wk_{p}")
            model.Add(wk == count_weekends(p))

            target_num = total_weekend_slots * pref.requested_shifts  # numerator with denom total_requested
            scaled = model.NewIntVar(0, total_weekend_slots * total_requested, f"wk_scaled_{p}")
            model.Add(scaled == wk * total_requested)

            dev = model.NewIntVar(0, total_weekend_slots * total_requested, f"wk_dev_{p}")
            model.AddAbsEquality(dev, scaled - target_num)
            penalties.append(W.w_weekend_deviation * dev)

    # Consecutive day limit (soft)
    day_work = {}
    for p in physicians:
        for d in days:
            v = model.NewBoolVar(f"work_{p}_{d}")
            model.AddMaxEquality(v, [x[(p,d,b,s)] for b in blocks for s in shift_types])
            day_work[(p,d)] = v

    k = W.max_consecutive_days
    if k >= 1 and len(days) > k:
        for p in physicians:
            for i in range(0, len(days) - k):
                window = days[i:i+k+1]
                all_work = model.NewBoolVar(f"allwork_{p}_{i}")
                model.Add(sum(day_work[(p,d)] for d in window) == (k+1)).OnlyEnforceIf(all_work)
                model.Add(sum(day_work[(p,d)] for d in window) != (k+1)).OnlyEnforceIf(all_work.Not())
                penalties.append(W.w_consecutive_violation * all_work)

    model.Minimize(sum(penalties))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 20.0
    solver.parameters.num_search_workers = 8

    status = solver.Solve(model)
    diagnostics = {"status": solver.StatusName(status)}
    assignments: List[Assignment] = []

    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        for d in days:
            for b in blocks:
                for s in shift_types:
                    for p in physicians:
                        if solver.Value(x[(p,d,b,s)]) == 1:
                            assignments.append(Assignment(date=d, block=b, shift_type=s, physician_id=p))

        diagnostics["objective"] = float(solver.ObjectiveValue())
        diagnostics["total_assignments"] = len(assignments)

    objective = int(solver.ObjectiveValue()) if status in (cp_model.OPTIMAL, cp_model.FEASIBLE) else -1
    return assignments, objective, diagnostics
