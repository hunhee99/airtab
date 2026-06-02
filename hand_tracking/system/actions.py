from dataclasses import dataclass
import subprocess
from typing import Callable

from AppKit import NSWorkspace
import pyautogui


@dataclass
class AppSwitcherSession:
    active: bool = False
    app_count: int = 0
    current_slot: int = 0


class ActionExecutor:
    def __init__(self) -> None:
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0.0
        self.actions: dict[str, Callable[[], None]] = {
            "app_next": self.app_switch_next,
            "app_prev": self.app_switch_prev,
        }
        self.app_switcher = AppSwitcherSession()

    def execute(self, action_name: str) -> None:
        action = self.actions.get(action_name)
        if action is None:
            print(f"[WARN] unknown action: {action_name}")
            return

        print(f"[INFO] action executed: {action_name}")
        action()

    def begin_app_switcher(self) -> tuple[bool, str, int]:
        if self.app_switcher.active:
            return True, self._switcher_message(), self.app_switcher.app_count

        app_count = self._count_regular_apps()
        if app_count < 2:
            return False, "app-switcher: not enough running apps", 0

        pyautogui.keyDown("command")
        pyautogui.press("tab")
        pyautogui.keyDown("shift")
        pyautogui.press("tab")
        pyautogui.keyUp("shift")

        self.app_switcher = AppSwitcherSession(
            active=True,
            app_count=app_count,
            current_slot=0,
        )
        print(f"[INFO] app switcher started: {app_count} apps")
        return True, self._switcher_message(), app_count

    def move_app_switcher_to(self, target_slot: int) -> tuple[bool, str]:
        if not self.app_switcher.active:
            return False, "app-switcher: not active"

        if self.app_switcher.app_count <= 1:
            return True, self._switcher_message()

        target_slot = min(max(target_slot, 0), self.app_switcher.app_count - 1)
        if target_slot == self.app_switcher.current_slot:
            return True, self._switcher_message()

        forward_steps = (
            target_slot - self.app_switcher.current_slot
        ) % self.app_switcher.app_count
        backward_steps = (
            self.app_switcher.current_slot - target_slot
        ) % self.app_switcher.app_count

        if forward_steps <= backward_steps:
            self._step_forward(forward_steps)
        else:
            self._step_backward(backward_steps)

        self.app_switcher.current_slot = target_slot
        print(
            f"[INFO] app switcher moved: "
            f"slot {target_slot + 1}/{self.app_switcher.app_count}"
        )
        return True, self._switcher_message()

    def release_app_switcher(self) -> tuple[bool, str]:
        if not self.app_switcher.active:
            return True, "app-switcher: idle"

        pyautogui.keyUp("command")
        final_slot = self.app_switcher.current_slot + 1
        app_count = self.app_switcher.app_count
        self.app_switcher = AppSwitcherSession()
        print(f"[INFO] app switcher released: slot {final_slot}/{app_count}")
        return True, f"app-switcher: selected {final_slot}/{app_count}"

    def reset(self) -> None:
        self.release_app_switcher()

    def app_switch_next(self) -> None:
        pyautogui.hotkey("command", "tab")

    def app_switch_prev(self) -> None:
        pyautogui.hotkey("command", "shift", "tab")

    def _count_regular_apps(self) -> int:
        apps = NSWorkspace.sharedWorkspace().runningApplications()
        app_count = sum(
            1
            for app in apps
            if app.localizedName() and app.activationPolicy() == 0
        )
        if app_count > 0:
            return app_count

        script = (
            'tell application "System Events" to count '
            "(every application process whose background only is false)"
        )
        result = subprocess.run(
            ["osascript", "-e", script],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            return 0

        try:
            return int(result.stdout.strip() or "0")
        except ValueError:
            return 0

    def _step_forward(self, steps: int) -> None:
        for _ in range(steps):
            pyautogui.press("tab")

    def _step_backward(self, steps: int) -> None:
        if steps <= 0:
            return

        pyautogui.keyDown("shift")
        try:
            for _ in range(steps):
                pyautogui.press("tab")
        finally:
            pyautogui.keyUp("shift")

    def _switcher_message(self) -> str:
        return (
            f"app-switcher: slot {self.app_switcher.current_slot + 1}/"
            f"{self.app_switcher.app_count}"
        )
