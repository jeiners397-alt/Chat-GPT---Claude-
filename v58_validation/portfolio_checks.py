"""Generic offline multiobjective research checks. No private data or broker access."""
def dominates(a,b):
    """Maximize pnl and minimize absolute drawdown."""
    return a[0]>=b[0] and a[1]<=b[1] and a!=b

def frontier(points):
    return [p for p in points if not any(dominates(q,p) for q in points)]

def maximum_drawdown(net_round_pnl):
    equity=peak=drawdown=0.0
    for p in net_round_pnl:
        equity+=p
        peak=max(peak,equity)
        drawdown=max(drawdown,peak-equity)
    return drawdown

def check_experimental_config(config):
    if config.get("mode")!="PAPER_ONLY" or config.get("real_enabled") is not False:
        return False
    if config.get("archived_wallets")!=[] or config.get("daily_order_limit") is not None:
        return False
    ids=[w["id"] for w in config["wallets"]]
    return len(ids)==len(set(ids)) and all(w.get("archived") is False for w in config["wallets"]) and set(config["telegram_roles"])=={"general","observation"}

def context_matches(expected,actual,available_ms,round_ms,max_age_ms=600000):
    return expected==actual and actual not in (None,"ND") and available_ms is not None and 0<round_ms-available_ms<=max_age_ms
