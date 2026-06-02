from dataclasses import dataclass


@dataclass
class HandFeatures:
    finger_pattern: list[int]
    index_tip_x: float
    index_tip_y: float


@dataclass
class GestureStatus:
    mode: str
    debug_text: str
    pointer_x: float | None = None
    pointer_y: float | None = None
