"""Eligibility adapter; not a reservation service.
Inputs must be trusted, account-bound observations. No paid fallback.
"""
def eligible(request,routes,now):
    if request.get("visibility") not in ("public","private") or not isinstance(request.get("max_minutes"),(int,float)) or not 0<request["max_minutes"]<=15:
        raise ValueError("invalid placement request")
    admitted=[];denied={}
    for route in routes:
        key=route["id"];obs=route.get("observation") or {};reason=None
        if not route.get("qualified"):reason="route not qualified"
        elif request["visibility"] not in route.get("visibility",[]):reason="visibility mismatch"
        elif request.get("graph",False) and not route.get("graph",False):reason="graph unsupported"
        elif request["source_kind"] not in route.get("source_kinds",[]):reason="source kind unsupported"
        elif route.get("funding")=="public-included":
            if request["visibility"]!="public":reason="public funding boundary"
        elif route.get("funding")!="included":reason="no included funding proof"
        elif obs.get("account")!=route.get("account") or not obs.get("account"):reason="account mismatch"
        elif not(isinstance(obs.get("observed_at"),(float,int)) and 0<=now-obs["observed_at"]<=120):reason="stale or absent observation"
        elif not isinstance(obs.get("remaining_minutes"),(float,int)) or obs["remaining_minutes"]<request["max_minutes"]*route.get("max_cost_factor",1):reason="insufficient included minutes"
        if reason:denied[key]=reason
        else:admitted.append(key)
    return {"eligible":admitted,"denied":denied,"reservation":False}
