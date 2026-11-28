"""Synthetic handcart rolling measurements under a single 35 kg protocol."""

from random import Random

PROTOCOL = "35 kg 试载 · 5 m 直道"
BAYS = ("石檐入口", "东货廊", "回筐位", "冷柜后门")
PATTERNS = (
    (48, 14, 0.18, 5.1),
    (130, 17, 0.21, 1.3),
    (55, 73, 0.24, 4.7),
    (62, 22, 0.83, 4.3),
)
NOISE = (8.0, 7.0, 0.055, 0.4)


def demo_rows() -> list[dict]:
    rng = Random(2026112508)
    rows = []
    for group, pattern in enumerate(PATTERNS):
        for index in range(16):
            variation = [rng.uniform(-spread, spread) for spread in NOISE]
            pull, drift, vibration, coast = [mean + offset for mean, offset in zip(pattern, variation)]
            number = group * 16 + index + 1
            rows.append({
                "sample_id": f"PT-C{number:02}",
                "bay": BAYS[index % len(BAYS)],
                "protocol": PROTOCOL,
                "pull_n": round(pull, 1),
                "drift_cm": round(drift, 1),
                "vibration_g": round(vibration, 3),
                "coast_m": round(coast, 2),
            })
    rows[-1].update({"pull_n": 84.0, "drift_cm": 41.0, "vibration_g": 0.48, "coast_m": 3.32})
    return rows
