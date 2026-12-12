from math import isfinite

def analyze(data):
    points = data['points']
    if not isinstance(points, list) or len(points) < 2:
        raise ValueError('At least two points required')
    for point in points:
        if (not isinstance(point, (list, tuple)) or len(point) != 2 or
                not all(type(value) in (int, float) and isfinite(value) for value in point)):
            raise ValueError('Each point needs a finite distance and elevation')
    sections = []
    for (start, low), (end, high) in zip(points, points[1:]):
        distance = end - start
        if distance <= 0:
            raise ValueError('Distances must strictly increase')
        rise = high - low
        if not all(isfinite(value) for value in (distance, rise)):
            raise ValueError('A section exceeds the supported numeric range')
        grade = 100 * (rise / distance)
        if not isfinite(grade):
            raise ValueError('A section grade exceeds the supported numeric range')
        sections.append((start, end, rise, grade))
    uphill = max(sections, key=lambda row: row[3])
    downhill = min(sections, key=lambda row: row[3])
    distance = points[-1][0] - points[0][0]
    gain = sum(max(0, row[2]) for row in sections)
    loss = sum(max(0, -row[2]) for row in sections)
    if not all(isfinite(value) for value in (distance, gain, loss)):
        raise ValueError('The profile exceeds the supported numeric range')
    return {
        'gainMeters': gain,
        'lossMeters': loss,
        'maxUphillPercent': round(max(0, uphill[3]), 6),
        'steepestUphillMeters': list(uphill[:2]) if uphill[3] > 0 else None,
        'distanceMeters': distance,
        'maxDownhillPercent': round(max(0, -downhill[3]), 6),
        'steepestDownhillMeters': list(downhill[:2]) if downhill[3] < 0 else None,
    }

if __name__ == "__main__":
    import json
    from pathlib import Path
    import sys
    try:
        path, = sys.argv[1:]
        result = analyze(json.loads(Path(path).read_text(encoding="utf-8")))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        sys.exit(2)
