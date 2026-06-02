import math

from hand_tracking.config import GESTURES
from hand_tracking.gestures.models import HandFeatures


class HandFeatureExtractor:
    def extract(self, hand_landmarks) -> HandFeatures:
        landmarks = hand_landmarks.landmark
        hand_scale = self._hand_scale(landmarks)
        return HandFeatures(
            finger_pattern=self._get_finger_pattern(landmarks, hand_scale),
            index_tip_x=landmarks[8].x,
            index_tip_y=landmarks[8].y,
        )

    def _hand_scale(self, landmarks) -> float:
        """손 크기(손목 -> 중지 첫마디 거리). 손이 멀고 가까움을 보정하는 기준."""
        wrist = landmarks[0]
        middle_mcp = landmarks[9]
        scale = math.hypot(middle_mcp.x - wrist.x, middle_mcp.y - wrist.y)
        return scale if scale > 1e-6 else 1e-6

    def _get_finger_pattern(self, landmarks, hand_scale: float) -> list[int]:
        margin = GESTURES.extended_margin * hand_scale

        # 검지/중지/약지/새끼: 끝(tip)이 둘째마디(pip)보다 margin 이상 위에 있어야 '펴짐'.
        # margin 덕분에 애매한 위치에서 0/1 이 깜빡이는 걸 막아준다.
        return [
            self._is_thumb_extended(landmarks, hand_scale),
            1 if (landmarks[6].y - landmarks[8].y) > margin else 0,
            1 if (landmarks[10].y - landmarks[12].y) > margin else 0,
            1 if (landmarks[14].y - landmarks[16].y) > margin else 0,
            1 if (landmarks[18].y - landmarks[20].y) > margin else 0,
        ]

    def _is_thumb_extended(self, landmarks, hand_scale: float) -> int:
        # 엄지는 좌우로 움직이므로 가로 거리로 판단(현재 제스처 로직엔 미사용이지만 디버그에 표시).
        margin = GESTURES.extended_margin * hand_scale
        return 1 if abs(landmarks[4].x - landmarks[2].x) > margin else 0
