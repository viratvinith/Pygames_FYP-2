PIXEL_SPEED_TO_KMH = 60


def speed_to_kmh(speed):
    """
    Convert simulator speed to approximate km/h.
    Keeps values realistic (30–90 km/h).
    """
    return round(speed * PIXEL_SPEED_TO_KMH, 2)