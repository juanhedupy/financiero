def to_float_safe(value):
    try:
        return float(value)
    except:
        return 0.0