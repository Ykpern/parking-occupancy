class Parking:

    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError('Capacity')
        self.spots = [False] * capacity

    def update(self, spot, occupied):
        if not 0 <= spot < len(self.spots):
            raise IndexError(spot)
        self.spots[spot] = bool(occupied)

    def report(self):
        return {'capacity': len(self.spots), 'occupied': sum(self.spots), 'available': len(self.spots) - sum(self.spots)}
if __name__ == '__main__':
    p = Parking(8)
    p.update(2, True)
    p.update(4, True)
    print(p.report())
