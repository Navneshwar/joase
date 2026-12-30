def nearby_meter_readings(readings, steps, tolerance):
    width = tolerance + 1
    buckets = {}
    for i, value in enumerate(readings):
        bucket = value // width
        # More distant buckets cannot hold a close enough reading.
        for near in (bucket - 1, bucket, bucket + 1):
            if near in buckets and abs(value - buckets[near]) <= tolerance:
                return True
        buckets[bucket] = value
        if i >= steps:
            del buckets[readings[i - steps] // width]
    return False
