def project(start,rate,months):
    return [round(start*(1+rate/100)**i) for i in range(months+1)]
def monthly_rate(start,end,days):
    if start is None or end is None or start<=0 or days<=0: return None
    return ((end/start)**(30/days)-1)*100
