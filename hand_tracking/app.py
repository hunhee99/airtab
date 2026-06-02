import time

import cv2

from hand_tracking.config import WINDOW
from hand_tracking.controllers.app_switcher import AppSwitcherController
from hand_tracking.gestures.engine import GestureEngine
from hand_tracking.gestures.models import GestureStatus
from hand_tracking.system.actions import ActionExecutor
from hand_tracking.ui.debug_overlay import DebugOverlay
from hand_tracking.vision.camera import open_camera
from hand_tracking.vision.feature_extractor import HandFeatureExtractor
from hand_tracking.vision.hand_tracker import HandTracker

# 카메라가 워밍업되기 전 첫 프레임이 실패할 수 있어, 이만큼 연속 실패해야 진짜 종료.
MAX_READ_FAILURES = 30


class HandGestureApp:
    def __init__(self) -> None:
        self.hand_tracker = HandTracker()
        self.feature_extractor = HandFeatureExtractor()
        self.gesture_engine = GestureEngine()
        self.action_executor = ActionExecutor()
        self.app_switcher = AppSwitcherController(
            action_executor=self.action_executor,
        )
        self.debug_overlay = DebugOverlay()

        self.cap = open_camera()
        self._read_failures = 0

        print("[INFO] 실행 시작")

    def run(self) -> None:
        try:
            while True:
                keep_running = self._process_next_frame()
                if not keep_running:
                    break
        except KeyboardInterrupt:
            print("\n[INFO] Ctrl+C로 종료")
        finally:
            self._cleanup()

    def _process_next_frame(self) -> bool:
        success, frame = self.cap.read()
        if not success:
            # macOS 카메라는 일시적으로 프레임을 못 줄 때가 있어 바로 종료하지 않고 잠깐 버틴다.
            self._read_failures += 1
            if self._read_failures >= MAX_READ_FAILURES:
                print("[ERROR] 프레임을 계속 읽을 수 없어 종료합니다.")
                return False
            time.sleep(0.05)
            return True
        self._read_failures = 0

        frame = cv2.flip(frame, 1)
        debug_text = "No hand"
        gesture_status = GestureStatus(mode="idle", debug_text=debug_text)

        results = self.hand_tracker.process(frame)
        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            features = self.feature_extractor.extract(hand_landmarks)
            gesture_status = self.gesture_engine.detect(features)
            debug_text = self.app_switcher.update(gesture_status)

            if WINDOW.show_window:
                self.debug_overlay.draw(frame, hand_landmarks, debug_text, features)
        else:
            self.gesture_engine.reset_all()
            debug_text = self.app_switcher.handle_no_hand()

        return self._handle_window(frame)

    def _handle_window(self, frame) -> bool:
        if WINDOW.show_window:
            cv2.imshow(WINDOW.window_name, frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                return False
            if key == ord("n"):
                self.action_executor.execute("app_next")
            if key == ord("p"):
                self.action_executor.execute("app_prev")
            return True

        time.sleep(0.001)
        return True

    def _cleanup(self) -> None:
        self.app_switcher.force_release()
        self.cap.release()
        if WINDOW.show_window:
            cv2.destroyAllWindows()
        self.hand_tracker.close()
        print("[INFO] 종료")


def main() -> None:
    app = HandGestureApp()
    app.run()
