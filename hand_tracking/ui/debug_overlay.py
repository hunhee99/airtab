import cv2
import mediapipe as mp

from hand_tracking.gestures.models import HandFeatures


class DebugOverlay:
    def __init__(self) -> None:
        self._drawing = mp.solutions.drawing_utils
        self._drawing_styles = mp.solutions.drawing_styles
        self._hands = mp.solutions.hands

    def draw(
        self,
        frame,
        hand_landmarks,
        debug_text: str,
        features: HandFeatures,
    ) -> None:
        height, width, _ = frame.shape
        self._draw_hand(frame, hand_landmarks)
        self._draw_landmark_indices(frame, hand_landmarks, width, height)
        self._draw_text(frame, hand_landmarks, width, height, debug_text)
        self._draw_pattern(frame, features)

    def _draw_hand(self, frame, hand_landmarks) -> None:
        self._drawing.draw_landmarks(
            frame,
            hand_landmarks,
            self._hands.HAND_CONNECTIONS,
            self._drawing_styles.get_default_hand_landmarks_style(),
            self._drawing_styles.get_default_hand_connections_style(),
        )

    def _draw_landmark_indices(self, frame, hand_landmarks, width: int, height: int) -> None:
        for index, landmark in enumerate(hand_landmarks.landmark):
            center_x = int(landmark.x * width)
            center_y = int(landmark.y * height)

            cv2.circle(frame, (center_x, center_y), 3, (255, 0, 0), -1)
            cv2.putText(
                frame,
                str(index),
                (center_x + 5, center_y - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.45,
                (0, 255, 0),
                1,
            )

    def _draw_text(
        self,
        frame,
        hand_landmarks,
        width: int,
        height: int,
        text: str,
    ) -> None:
        wrist = hand_landmarks.landmark[0]
        wrist_x = int(wrist.x * width)
        wrist_y = int(wrist.y * height)

        cv2.putText(
            frame,
            text,
            (max(10, wrist_x - 160), max(30, wrist_y - 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 0, 255),
            2,
        )

    def _draw_pattern(self, frame, features: HandFeatures) -> None:
        cv2.putText(
            frame,
            (
                f"pattern={features.finger_pattern} "
                f"tip=({features.index_tip_x:.2f}, {features.index_tip_y:.2f})"
            ),
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 0),
            2,
        )
