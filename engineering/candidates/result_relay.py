"""RESULT-RELAY v1: fixed GF(3) second phase on a snapshot of native output."""
def relay_coordinates(T, r, y):
    mask = tuple(int(t == 2 and v == 2) for t, v in zip(T, r))
    delta = tuple(mask[i] * y[(i + 1) % 3] for i in range(3))
    return tuple((y[i] + delta[i]) % 3 for i in range(3)), delta
