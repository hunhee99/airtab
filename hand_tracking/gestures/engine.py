from dataclasses import dataclass

from hand_tracking.config import DEBUG, GESTURES
from hand_tracking.gestures.models import GestureStatus, HandFeatures


@dataclass
class PointerState:
    smoothed_x: float | None = None
    smoothed_y: float | None = None
    miss_count: int = 0


@dataclass
class StabilizerState:
    """제스처가 N 프레임 연속으로 같아야 모드를 바꾸도록 잡아주는 상태."""

    stable_mode: str = "idle"
    candidate_mode: str = "idle"
    candidate_count: int = 0


class GestureEngine:
    def __init__(self) -> None:
        self.pointer_state = PointerState()
        self.stabilizer = StabilizerState()

    def detect(self, features: HandFeatures) -> GestureStatus:
        raw_mode = self._classify(features)
        mode = self._stabilize(raw_mode)

        if mode == "selector_open":
            self.pointer_state.miss_count = 0
            if DEBUG.enabled:
                print(f"[DEBUG] selector open pattern={features.finger_pattern}")
            return GestureStatus(
                mode="selector_open",
                debug_text="selector: ready",
            )

        if mode == "selector_point":
            pointer_x, pointer_y = self._smooth_pointer(
                features.index_tip_x,
                features.index_tip_y,
            )
            self.pointer_state.miss_count = 0

            if DEBUG.enabled:
                print(
                    f"[DEBUG] selector point "
                    f"x={pointer_x:.3f} y={pointer_y:.3f} "
                    f"pattern={features.finger_pattern}"
                )

            return GestureStatus(
                mode="selector_point",
                debug_text=f"selector: pointing x={pointer_x:.2f}",
                pointer_x=pointer_x,
                pointer_y=pointer_y,
            )

        if mode == "selector_commit":
            self.pointer_state.miss_count = 0
            return GestureStatus(
                mode="selector_commit",
                debug_text="selector: confirm",
            )

        self.pointer_state.miss_count += 1
        if self.pointer_state.miss_count >= GESTURES.miss_tolerance:
            self.pointer_state.smoothed_x = None
            self.pointer_state.smoothed_y = None

        return GestureStatus(
            mode="idle",
            debug_text=f"pattern={features.finger_pattern}",
        )

    def reset_all(self) -> None:
        self.pointer_state = PointerState()
        self.stabilizer = StabilizerState()

    def _classify(self, features: HandFeatures) -> str:
        if self._is_open_hand(features):
            return "selector_open"
        if self._is_index_only(features):
            return "selector_point"
        if self._is_fist(features):
            return "selector_commit"
        return "idle"

    def _stabilize(self, raw_mode: str) -> str:
        """raw_mode 가 N 프레임 연속될 때만 stable_mode 를 갱신해 떨림을 막는다."""
        if raw_mode == self.stabilizer.stable_mode:
            self.stabilizer.candidate_mode = raw_mode
            self.stabilizer.candidate_count = 0
            return self.stabilizer.stable_mode

        if raw_mode == self.stabilizer.candidate_mode:
            self.stabilizer.candidate_count += 1
        else:
            self.stabilizer.candidate_mode = raw_mode
            self.stabilizer.candidate_count = 1

        if self.stabilizer.candidate_count >= GESTURES.stabilization_frames:
            self.stabilizer.stable_mode = raw_mode
            self.stabilizer.candidate_count = 0

        return self.stabilizer.stable_mode

    def _is_open_hand(self, features: HandFeatures) -> bool:
        pattern = features.finger_pattern
        return pattern[1] == 1 and pattern[2] == 1 and pattern[3] == 1 and pattern[4] == 1

    def _is_index_only(self, features: HandFeatures) -> bool:
        pattern = features.finger_pattern
        return pattern[1] == 1 and (pattern[2] + pattern[3] + pattern[4]) <= 1

    def _is_fist(self, features: HandFeatures) -> bool:
        pattern = features.finger_pattern
        return pattern[1] == 0 and pattern[2] == 0 and pattern[3] == 0 and pattern[4] == 0

    def _smooth_pointer(self, raw_x: float, raw_y: float) -> tuple[float, float]:
        if self.pointer_state.smoothed_x is None:
            self.pointer_state.smoothed_x = raw_x
        else:
            self.pointer_state.smoothed_x = (
                GESTURES.ema_alpha * raw_x
                + (1.0 - GESTURES.ema_alpha) * self.pointer_state.smoothed_x
            )

        if self.pointer_state.smoothed_y is None:
            self.pointer_state.smoothed_y = raw_y
        else:
            self.pointer_state.smoothed_y = (
                GESTURES.ema_alpha * raw_y
                + (1.0 - GESTURES.ema_alpha) * self.pointer_state.smoothed_y
            )

        return self.pointer_state.smoothed_x, self.pointer_state.smoothed_y
