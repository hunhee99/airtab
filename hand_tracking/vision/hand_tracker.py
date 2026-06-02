import cv2
import mediapipe as mp

from hand_tracking.config import MEDIAPIPE


class HandTracker:
    def __init__(self) -> None:
        self._hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            model_complexity=MEDIAPIPE.model_complexity,
            min_detection_confidence=MEDIAPIPE.min_detection_confidence,
            min_tracking_confidence=MEDIAPIPE.min_tracking_confidence,
        )

    def process(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return self._hands.process(rgb_frame)

    def close(self) -> None:
        self._hands.close()
