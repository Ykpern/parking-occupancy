from parking_model import Parking
p = Parking(3)
p.update(1, True)
p.update(1, True)
assert p.report() == {'capacity': 3, 'occupied': 1, 'available': 2}
p.update(1, False)
assert p.report()['available'] == 3
print('Parking tests passed')
