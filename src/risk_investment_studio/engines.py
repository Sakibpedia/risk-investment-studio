"""Analytical engines bundled in Risk & Investment Studio.

Every engine is deterministic, offline and auditable.
Copyright (c) 2026 S M Nazmuz Sakib <sakibpedia@gmail.com>
SPDX-License-Identifier: MIT
"""

from __future__ import annotations

import math
import statistics
from typing import Any

def engine_cost_benefit(data: dict[str, Any]) -> dict[str, Any]:
    """Net present value, internal rate of return and payback period."""
    flows = [float(v) for v in data["cashflows"]]
    rate = float(data.get("discount_rate", 0.05))
    npv = sum(v / (1 + rate) ** i for i, v in enumerate(flows))
    def value(r):
        return sum(v / (1 + r) ** i for i, v in enumerate(flows))
    lo, hi = -0.99, 10.0
    if value(lo) * value(hi) < 0:
        for _ in range(80):
            mid = (lo + hi) / 2
            if value(lo) * value(mid) <= 0:
                hi = mid
            else:
                lo = mid
        irr = (lo + hi) / 2
    else:
        irr = None
    cumulative = 0.0
    payback = None
    for i, v in enumerate(flows):
        cumulative += v
        if cumulative >= 0 and i > 0:
            payback = i
            break
    return {"npv": round(npv, 3), "irr": round(irr, 4) if irr is not None else None,
            "payback_year": payback, "discount_rate": rate}

def insight_cost_benefit(result: dict[str, Any]) -> str:
    """Interpret the result in plain language."""
    verdict = "accept" if result["npv"] > 0 else "reject"
    return f"AI analyst: {verdict} the project; NPV is {result['npv']} at {result['discount_rate']:.1%}."

def engine_risk_econometrics(data: dict[str, Any]) -> dict[str, Any]:
    """Value-at-risk, expected shortfall and volatility persistence."""
    returns = [float(v) for v in data["returns"]]
    if len(returns) < 2:
        raise ValueError("at least two returns are required")
    level = float(data.get("confidence", 0.95))
    ordered = sorted(returns)
    index = max(0, int((1 - level) * len(ordered)) - 1)
    var = ordered[index]
    tail = ordered[:index + 1]
    es = statistics.fmean(tail) if tail else var
    mean = statistics.fmean(returns)
    variance = sum((v - mean) ** 2 for v in returns) / len(returns)
    persistence = abs(returns[-1] - mean) / math.sqrt(variance) if variance else 0.0
    return {"var": round(var, 4), "expected_shortfall": round(es, 4),
            "volatility": round(math.sqrt(variance), 4), "z_score": round(persistence, 3),
            "confidence": level}

def insight_risk_econometrics(result: dict[str, Any]) -> str:
    """Interpret the result in plain language."""
    return (f"AI analyst: at {result['confidence']:.0%} confidence the expected shortfall "
            f"is {result['expected_shortfall']}.")

def engine_portfolio_optimizer(data: dict[str, Any]) -> dict[str, Any]:
    """Find the risk-adjusted optimal two-asset weight using a grid search."""
    r1 = [float(v) for v in data["asset_a"]]
    r2 = [float(v) for v in data["asset_b"]]
    if len(r1) != len(r2) or not r1:
        raise ValueError("both return series must be aligned and non-empty")
    rf = float(data.get("risk_free", 0.0))
    best = None
    for step in range(101):
        w = step / 100
        series = [w * a + (1 - w) * b for a, b in zip(r1, r2)]
        mean = statistics.fmean(series)
        sd = statistics.pstdev(series)
        sharpe = (mean - rf) / sd if sd else 0.0
        if best is None or sharpe > best["sharpe"]:
            best = {"weight_a": round(w, 2), "sharpe": round(sharpe, 4),
                    "return": round(mean, 4), "risk": round(sd, 4)}
    return best

def insight_portfolio_optimizer(result: dict[str, Any]) -> str:
    """Interpret the result in plain language."""
    return (f"AI analyst: the highest Sharpe ratio is {result['sharpe']} with "
            f"{result['weight_a']:.0%} in asset A.")

def engine_stress_test(data: dict[str, Any]) -> dict[str, Any]:
    """Apply a negative shock and compute stressed loss and remaining value."""
    value = float(data["portfolio_value"])
    shock = float(data["shock_pct"]) / 100
    recovery = float(data.get("recovery_pct", 0)) / 100
    loss = value * shock * (1 - recovery)
    remaining = value - loss
    var = float(data.get("var_pct", 0)) / 100 * value
    return {"initial_value": value, "shock_pct": shock * 100,
            "stressed_loss": round(loss, 3), "remaining_value": round(remaining, 3),
            "var_limit": round(var, 3), "breaches_var": loss > var and var > 0}

def insight_stress_test(result: dict[str, Any]) -> str:
    """Interpret the result in plain language."""
    state = "breaches" if result["breaches_var"] else "stays within"
    return f"AI analyst: the shock {state} the VaR limit; stressed loss is {result['stressed_loss']}."

ENGINES: dict[str, dict[str, Any]] = {
    "cost_benefit": {"title": 'Cost Benefit', "desc": 'Net present value, internal rate of return and payback period.', "analyze": engine_cost_benefit, "insight": insight_cost_benefit, "sample": {'cashflows': [-1000, 400, 500, 400], 'discount_rate': 0.08}},
    "risk_econometrics": {"title": 'Risk Econometrics', "desc": 'Value-at-risk, expected shortfall and volatility persistence.', "analyze": engine_risk_econometrics, "insight": insight_risk_econometrics, "sample": {'returns': [0.01, -0.02, 0.005, -0.03, 0.02, -0.01], 'confidence': 0.95}},
    "portfolio_optimizer": {"title": 'Portfolio Optimizer', "desc": 'Find the risk-adjusted optimal two-asset weight using a grid search.', "analyze": engine_portfolio_optimizer, "insight": insight_portfolio_optimizer, "sample": {'asset_a': [0.01, 0.02, -0.01, 0.03], 'asset_b': [0.005, 0.004, 0.006, 0.003], 'risk_free': 0.001}},
    "stress_test": {"title": 'Stress Test', "desc": 'Apply a negative shock and compute stressed loss and remaining value.', "analyze": engine_stress_test, "insight": insight_stress_test, "sample": {'portfolio_value': 100000, 'shock_pct': 25, 'recovery_pct': 10, 'var_pct': 15}},
}
