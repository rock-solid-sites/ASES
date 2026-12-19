from decimal import Decimal, InvalidOperation
from live_observation_v0 import observation

def amount(x):
    if type(x) not in (int,float,str): raise ValueError('invalid amount')
    d=Decimal(str(x))
    if not d.is_finite(): raise ValueError('invalid amount')
    return d

def probe(provider,url,transport):
    code,p=transport(url)
    data=None
    if code==200:
        try:
            if provider=='vercel':
                balance=amount(p['balance']); used=amount(p['total_used'])
            else:
                p=p['data']; used=amount(p['total_usage']); balance=amount(p['total_credits'])-used
            data={'currency':'USD','remaining':str(balance),'used':str(used)}
        except (KeyError,TypeError,ValueError,InvalidOperation): pass
    return [observation(provider,provider+':credential-scoped','credit_balance',url,code,data)]

def vercel_probe(transport): return probe('vercel','https://ai-gateway.vercel.sh/v1/credits',transport)
def openrouter_probe(transport): return probe('openrouter','https://openrouter.ai/api/v1/credits',transport)
