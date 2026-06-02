"""맥 내장 카메라를 골라서 여는 책임만 가진 모듈.

macOS 의 Continuity Camera 때문에 아이폰 카메라가 켜지는 문제를 막기 위해,
AVFoundation 으로 카메라 목록을 받아 '내장(Built-in)' 카메라의 인덱스를 찾아 엽니다.
AVFoundation 을 못 쓰는 환경이면 그냥 index 0 으로 떨어집니다.
"""

from __future__ import annotations

import time

import cv2

from hand_tracking.config import CAMERA


def _list_camera_names() -> list[tuple[str, bool]]:
    """(이름, 내장여부) 목록을 OpenCV 가 보는 것과 같은 순서로 반환.

    AVFoundation 을 쓸 수 없으면 빈 목록을 반환합니다.
    """
    try:
        import AVFoundation as AV
    except ImportError:
        return []

    # 내장 카메라 타입만 조회한다. External / ContinuityCamera 타입을 조회하면
    # macOS 가 아이폰(Continuity Camera)을 깨우려고 연결을 시도하기 때문이다.
    device_types = [
        "AVCaptureDeviceTypeBuiltInWideAngleCamera",
    ]
    session = AV.AVCaptureDeviceDiscoverySession.discoverySessionWithDeviceTypes_mediaType_position_(
        device_types,
        AV.AVMediaTypeVideo,
        0,  # AVCaptureDevicePositionUnspecified
    )

    cameras: list[tuple[str, bool]] = []
    for device in session.devices():
        name = str(device.localizedName() or "")
        is_builtin = "BuiltIn" in str(device.deviceType() or "")
        cameras.append((name, is_builtin))
    return cameras


def select_camera_index() -> int:
    """열어야 할 카메라 인덱스를 결정한다."""
    if CAMERA.index is not None:
        return CAMERA.index

    cameras = _list_camera_names()
    if not cameras:
        return 0

    excluded = CAMERA.exclude_name_keywords

    def is_excluded(name: str) -> bool:
        lowered = name.lower()
        return any(keyword in lowered for keyword in excluded)

    # 1순위: 내장 타입이면서 제외 단어가 없는 카메라.
    for index, (name, is_builtin) in enumerate(cameras):
        if is_builtin and not is_excluded(name):
            return index

    # 2순위: 제외 단어만 없는 카메라.
    for index, (name, _is_builtin) in enumerate(cameras):
        if not is_excluded(name):
            return index

    return 0


def open_camera() -> cv2.VideoCapture:
    """내장 카메라를 열어 VideoCapture 를 반환한다."""
    index = select_camera_index()
    cap = cv2.VideoCapture(index, CAMERA.video_backend)
    if not cap.isOpened():
        raise RuntimeError(
            f"카메라를 열 수 없습니다 (index={index}). "
            "다른 앱이 카메라를 쓰고 있거나 카메라 권한이 없을 수 있습니다."
        )

    # macOS 카메라는 첫 프레임이 나오기까지 잠깐 걸린다. 한 장 받힐 때까지 워밍업.
    for _ in range(30):
        success, _frame = cap.read()
        if success:
            break
        time.sleep(0.1)

    print(f"[INFO] 카메라 열림: index={index}")
    return cap
