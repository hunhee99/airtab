"""Centralized configuration grouped by domain.

값만 바꾸면 동작이 바뀌도록 의도된 곳입니다. 코드 로직은 건드리지 마세요.
"""

from dataclasses import dataclass, field

import cv2


@dataclass(frozen=True)
class WindowConfig:
    show_window: bool = True
    window_name: str = "Hand Tracking"


@dataclass(frozen=True)
class CameraConfig:
    video_backend: int = cv2.CAP_AVFOUNDATION

    # index 를 None 으로 두면 맥 내장 카메라를 자동으로 찾아서 엽니다.
    # 아이폰(Continuity Camera)이 잡히는 문제를 막기 위한 기본값입니다.
    # 특정 카메라를 강제하려면 정수 인덱스를 직접 넣으세요.
    index: int | None = None

    # 자동 선택 시, 이런 단어가 이름에 들어간 카메라는 절대 고르지 않습니다.
    exclude_name_keywords: tuple[str, ...] = (
        "iphone",
        "ipad",
        "continuity",
        "desk view",
        "데스크뷰",
    )


@dataclass(frozen=True)
class MediaPipeConfig:
    model_complexity: int = 0
    min_detection_confidence: float = 0.6
    min_tracking_confidence: float = 0.5


@dataclass(frozen=True)
class GestureConfig:
    # 손이 잠깐 안 잡혀도 버티는 프레임 수.
    miss_tolerance: int = 6

    # 포인터(검지) 위치 부드럽게 만드는 정도. 1에 가까울수록 즉각적, 작을수록 부드러움.
    ema_alpha: float = 0.6

    # 손가락이 "확실히 펴졌다"고 볼 최소 간격(손 크기 대비 비율).
    # 값을 키우면 더 확실히 펴야 인식 -> 떨림 감소, 너무 키우면 둔해짐.
    extended_margin: float = 0.06

    # 같은 제스처가 이만큼 연속으로 잡혀야 모드를 바꿉니다(떨림/오인식 방지).
    stabilization_frames: int = 3

    app_switcher_release_timeout_sec: float = 1.5
    app_switcher_move_threshold: float = 0.05


@dataclass(frozen=True)
class DebugConfig:
    enabled: bool = False


WINDOW = WindowConfig()
CAMERA = CameraConfig()
MEDIAPIPE = MediaPipeConfig()
GESTURES = GestureConfig()
DEBUG = DebugConfig()
