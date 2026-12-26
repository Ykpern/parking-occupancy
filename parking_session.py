"""Process a vehicle occupancy event stream, record duplicate sensor events, peak utilization and capacity overflow attempts."""
from parking_model import Parking

def base_run(data):
    p = Parking(data['capacity'])
    history = []
    duplicates = 0
    invalid = []
    for i, e in enumerate(data['events']):
        try:
            if not 0 <= e['spot'] < len(p.spots):
                raise IndexError('Spot outside capacity')
            old = p.spots[e['spot']]
            p.update(e['spot'], e['occupied'])
            duplicates += old == bool(e['occupied'])
            history.append({'index': i, **p.report()})
        except IndexError as exc:
            invalid.append({'index': i, 'reason': str(exc)})
    return {'history': history, 'final': p.report(), 'duplicates': duplicates, 'invalid': invalid, 'peak_utilization': max((r['occupied'] / r['capacity'] for r in history), default=0)}


from occupancy_journal import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
