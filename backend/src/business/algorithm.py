"""Cluster rolling symptoms and build per-cart inspection tickets."""

from math import isfinite

import numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import pairwise_distances, silhouette_samples
from sklearn.preprocessing import StandardScaler

from .benches import GENERAL, group_bench, summary_text
from .measurements import measurement_matrix

BOUNDARY = 0.15


def analyze(rows: list[dict], parameter: float) -> dict:
    if not isfinite(parameter) or not 2 <= parameter <= 7 or parameter != int(parameter):
        raise ValueError("切分组数须为 2 到 7 的整数。")
    count = int(parameter)
    ordered = sorted(rows, key=lambda row: row["sample_id"])
    measurements = measurement_matrix(ordered, count)
    standardized = StandardScaler().fit_transform(measurements)
    memberships = AgglomerativeClustering(n_clusters=count, linkage="ward").fit_predict(standardized)
    separations = silhouette_samples(standardized, memberships)
    sorted_groups = sorted(
        (np.flatnonzero(memberships == membership) for membership in range(count)),
        key=lambda indices: int(indices[0]),
    )

    reviewed = 0
    stations = set()
    tickets = []
    for number, indices in enumerate(sorted_groups, 1):
        medians = np.median(measurements[indices], axis=0)
        distances = pairwise_distances(standardized[indices])
        representative = int(indices[int(np.argmin(distances.sum(axis=1)))])
        assigned = group_bench(medians)
        group_summary = summary_text(len(indices), medians)
        for i in indices:
            separation = float(separations[i])
            requires_review = separation < BOUNDARY or len(indices) == 1
            assigned_bench = GENERAL if requires_review else assigned
            reviewed += requires_review
            stations.add(assigned_bench.name)
            tickets.append((i != representative, number, int(i), {
                "sample_id": ordered[i]["sample_id"],
                "bay": ordered[i]["bay"],
                "group": f"组 {number:02}",
                "silhouette": round(separation, 4),
                "representative": ordered[representative]["sample_id"],
                "summary": group_summary,
                "station": assigned_bench.name,
                "action": assigned_bench.action,
            }))

    tickets.sort(key=lambda entry: entry[:3])
    return {
        "summary": f"{len(ordered)} 辆手推车分成 {count} 组，涉及 {len(stations)} 张首检台，{reviewed} 辆待先复测。",
        "metrics": [
            {"label": "滚测车辆", "value": len(ordered)},
            {"label": "工况组数", "value": count},
            {"label": "平均轮廓系数", "value": round(float(separations.mean()), 4)},
            {"label": "边界或单车待复测", "value": reviewed},
        ],
        "rows": [ticket for _, _, _, ticket in tickets],
        "notes": [
            "组代表排在前面，来自实测车辆。组统计保留测量原单位。",
            "组号按各组最小车号编排，重跑同一批次结果可重复。",
            "定向首检先比组中位数的启动力 80 N、横漂 28 cm、振动 0.38 g 和滑距 3 m 工作参考；超过参考按偏离幅度分台。",
            "偏离幅度按 32 N、20 cm、0.23 g 和 1.3 m 归一。其中滑距越短偏离越大，与启动力取较高项评价阻力。",
            "轮廓低于 0.15 的样本或单车组先综合复测。现场拆检后由检修员确认故障。",
        ],
    }
