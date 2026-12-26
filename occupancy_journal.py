"""Idempotent occupancy transitions and capacity utilization journal."""

def analyze(data):
    capacity=data["capacity"]
    occupied=set(); rows=[]; invalid=duplicate=0
    for i,event in enumerate(data["events"]):
        spot=event["spot"]
        if not 1<=spot<=capacity:
            invalid+=1; continue
        expected=event["occupied"]
        previous=spot in occupied
        if previous==expected: duplicate+=1
        elif expected: occupied.add(spot)
        else: occupied.remove(spot)
        rows.append({"event":i,"occupancy":len(occupied),"free":capacity-len(occupied),"changed":previous!=expected})
    return {"journal":rows,"invalid":invalid,"duplicates":duplicate,"peak":max((x["occupancy"] for x in rows),default=0)}
