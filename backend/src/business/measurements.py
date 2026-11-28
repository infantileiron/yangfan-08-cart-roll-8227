"""Validate the common rolling bench protocol and its raw measurements."""

from math import isfinite

import numpy as np

FEATURES = (
    ("pull_n", "启动力", 250.0),
    ("drift_cm", "横漂", 200.0),
    ("vibration_g", "振动 RMS", 2.0),
    ("coast_m", "滑距", 20.0),
)


def measurement_matrix(rows: list[dict], cluster_count: int) -> np.ndarray:
    if not 8 <= len(rows) <= 500:
        raise ValueError("每张编队单需要 8 至 500 辆已滚测手推车。")
    if len({row["protocol"] for row in rows}) != 1:
        raise ValueError("请拆开不同试载或测线规程的车辆，再逐批编队。")
    identifiers = set()
    matrix = []
    for row in rows:
        identifier = row["sample_id"]
        if identifier in identifiers:
            raise ValueError(f"车号 {identifier} 重复。")
        identifiers.add(identifier)
        values = []
        for key, label, maximum in FEATURES:
            value = row.get(key)
            if value is None or not isfinite(value) or not 0 <= value <= maximum:
                raise ValueError(f"{identifier} 的{label}须介于 0 和 {maximum:g}。")
            values.append(value)
        matrix.append(values)
    if len(set(map(tuple, matrix))) < cluster_count:
        raise ValueError("实际不同的滚测工况少于目标组数，请下调组数后再运行。")
    return np.asarray(matrix, dtype=np.float64)
