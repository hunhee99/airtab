# Hand — 손동작으로 맥 화면 제어

웹캠으로 손을 추적해 제스처로 macOS 앱 전환기를 조작하는 프로젝트입니다.

## 실행

```bash
.venv/bin/python main.py        # 또는: source .venv/bin/activate && python main.py
```

처음 실행 시 터미널(또는 실행 앱)에 **카메라 권한**을 허용해야 합니다.
종료는 영상 창에서 `q`.

## 제스처

| 손 모양 | 모드 | 동작 |
| --- | --- | --- |
| ✋ 손바닥 펴기 | `selector_open` | 앱 전환기 켜기 (Cmd+Tab) |
| ☝️ 검지만 펴기 | `selector_point` | 검지를 좌우로 움직여 앱 선택 이동 |
| ✊ 주먹 | `selector_commit` | 현재 앱 선택 확정 |

키보드(영상 창 포커스 상태): `n` 다음 앱, `p` 이전 앱, `q` 종료.

## 카메라 — 아이폰이 켜지는 문제

macOS Continuity Camera 때문에 아이폰 카메라가 잡힐 수 있어, 기본값은
**내장 카메라를 자동으로 골라** 엽니다 (`hand_tracking/vision/camera.py`).
특정 카메라를 강제하려면 `hand_tracking/config.py` 의 `CameraConfig.index` 에
정수 인덱스를 넣으세요. (`index=None` 이면 자동 선택)

## 인식이 잘 안 될 때 (튜닝)

모두 `hand_tracking/config.py` 의 `GestureConfig` 값으로 조정합니다.

- `extended_margin` — 손가락을 "확실히" 펴야 인식되는 정도. **키우면** 떨림이 줄지만 둔해집니다.
- `stabilization_frames` — 같은 제스처가 몇 프레임 연속돼야 모드를 바꿀지. **키우면** 오인식이 줄지만 반응이 느려집니다.
- `ema_alpha` — 포인터(검지) 움직임 부드러움. 작을수록 부드럽고, 클수록 즉각적입니다.
- MediaPipe 인식 신뢰도는 `MediaPipeConfig.min_detection_confidence` / `min_tracking_confidence`.

## 구조

자세한 모듈 책임은 [`ARCHITECTURE.md`](ARCHITECTURE.md) 참고.
