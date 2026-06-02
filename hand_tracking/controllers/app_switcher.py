from dataclasses import dataclass
import time

from hand_tracking.config import GESTURES
from hand_tracking.gestures.models import GestureStatus
from hand_tracking.system.actions import ActionExecutor


@dataclass
class AppSwitcherState:
    active: bool = False
    app_count: int = 0
    selected_slot: int = 0
    last_interaction_time: float = 0.0
    pointer_anchor_x: float | None = None


class AppSwitcherController:
    def __init__(self, action_executor: ActionExecutor) -> None:
        self.action_executor = action_executor
        self.state = AppSwitcherState()

    def update(self, gesture: GestureStatus) -> str:
        now = time.time()

        if gesture.mode == "selector_open":
            if not self.state.active:
                success, message, app_count = self.action_executor.begin_app_switcher()
                if not success:
                    self.reset()
                    return message

                self.state = AppSwitcherState(
                    active=True,
                    app_count=app_count,
                    selected_slot=0,
                    last_interaction_time=now,
                    pointer_anchor_x=None,
                )
                return message

            self.state.last_interaction_time = now
            self.state.pointer_anchor_x = None
            return self._status_message()

        if not self.state.active:
            return "app-switcher: open palm"

        if gesture.mode == "selector_point" and gesture.pointer_x is not None:
            self.state.last_interaction_time = now
            target_slot = self._target_slot_from_pointer(gesture.pointer_x)

            if target_slot != self.state.selected_slot:
                success, message = self.action_executor.move_app_switcher_to(target_slot)
                if not success:
                    self.reset()
                    return message

                self.state.selected_slot = target_slot
                self.state.pointer_anchor_x = gesture.pointer_x
                return message

            return self._status_message()

        if gesture.mode == "selector_commit":
            self.state.last_interaction_time = now
            return self._commit()

        if now - self.state.last_interaction_time >= GESTURES.app_switcher_release_timeout_sec:
            return self._commit()

        self.state.pointer_anchor_x = None
        return "app-switcher: move index, then make fist to select"

    def handle_no_hand(self) -> str:
        if not self.state.active:
            return "No hand"

        if time.time() - self.state.last_interaction_time >= GESTURES.app_switcher_release_timeout_sec:
            return self._commit()

        return "app-switcher: waiting, make fist to select"

    def force_release(self) -> None:
        self.action_executor.release_app_switcher()
        self.reset()

    def reset(self) -> None:
        self.state = AppSwitcherState()

    def _commit(self) -> str:
        _, message = self.action_executor.release_app_switcher()
        self.reset()
        return message

    def _status_message(self) -> str:
        return (
            f"app-switcher: slot {self.state.selected_slot + 1}/"
            f"{self.state.app_count}, make fist to select"
        )

    def _target_slot_from_pointer(self, pointer_x: float) -> int:
        if self.state.app_count <= 1:
            return 0

        if self.state.pointer_anchor_x is None:
            self.state.pointer_anchor_x = pointer_x
            return self.state.selected_slot

        delta_x = pointer_x - self.state.pointer_anchor_x
        if abs(delta_x) < GESTURES.app_switcher_move_threshold:
            return self.state.selected_slot

        step_delta = int(delta_x / GESTURES.app_switcher_move_threshold)
        if step_delta == 0:
            step_delta = 1 if delta_x > 0 else -1

        return min(
            self.state.app_count - 1,
            max(0, self.state.selected_slot + step_delta),
        )
