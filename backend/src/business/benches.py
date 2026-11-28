"""Map group median symptoms to suggested first inspection benches."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Bench:
    name: str
    action: str


GENERAL = Bench("综合复测台", "复核场地与试载，按原规程再测一趟")
ROLL = Bench("轮架阻力台", "先测单轮空转阻力，检查轴承与轮罩有无卷入物")
DIRECTION = Bench("导向定位台", "先复测左右间隙并检查万向轮回正与轮架定位")
VIBRATION = Bench("颠簸振动台", "先用平板找跳点并检查轮胎圆度、紧固件和踏面")


def group_bench(medians: np.ndarray) -> Bench:
    pull, drift, vibration, coast = medians
    comparisons = (
        (max((pull - 80) / 32, (3 - coast) / 1.3), ROLL),
        ((drift - 28) / 20, DIRECTION),
        ((vibration - 0.38) / 0.23, VIBRATION),
    )
    excess, bench = max(comparisons, key=lambda pair: pair[0])
    return bench if excess > 0 else GENERAL


def summary_text(size: int, medians: np.ndarray) -> str:
    pull, drift, vibration, coast = medians
    return f"{size} 辆 | 中位启力 {pull:.1f} N · 横漂 {drift:.1f} cm · 振动 {vibration:.2f} g · 滑距 {coast:.2f} m"
