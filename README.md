# airtab

웹캠에 비친 손동작만으로 macOS 앱 전환기(Cmd+Tab)를 조작하는 프로젝트입니다.
키보드에 손을 올리지 않고, 손바닥을 펴고 검지로 가리키고 주먹을 쥐는 것만으로 앱을 골라 전환합니다.

MediaPipe 손 추적 위에 가벼운 제스처 엔진과 macOS 자동화를 얹어, 미리보기 창 없이 백그라운드에서 동작합니다.

## 동작 방식

| 손 모양 | 동작 |
| --- | --- |
| ✋ 손바닥 펴기 | 앱 전환기 열기 |
| ☝️ 검지 가리키기 | 검지를 좌우로 움직여 앱 선택 이동 |
| ✊ 주먹 쥐기 | 현재 앱으로 전환 확정 |

손을 내리면 잠시 후 선택이 자동으로 확정됩니다.

## 특징

- **내장 카메라 자동 선택** — AVFoundation으로 맥 내장 카메라만 골라 열어, 아이폰(Continuity Camera)을 깨우지 않습니다.
- **안정적인 인식** — 손 크기 대비 마진과 N프레임 디바운스로 제스처 떨림과 오인식을 줄였습니다.
- **백그라운드 동작** — 기본은 미리보기 창 없이 실행되며, 디버깅이 필요할 때만 영상 창을 켤 수 있습니다.

## 설치

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 실행

```bash
python main.py
```

- 첫 실행 시 카메라 권한을 허용해야 합니다.
- 기본은 미리보기 창 없이 백그라운드로 동작하며, 종료는 `Ctrl+C` 입니다.
- 영상으로 디버깅하려면 `hand_tracking/config.py` 의 `WindowConfig.show_window` 를 `True` 로 바꾸세요.
  영상 창에서 `q` 종료, `n` 다음 앱, `p` 이전 앱 단축키가 함께 켜집니다.

## 설정

대부분의 동작은 [`hand_tracking/config.py`](hand_tracking/config.py) 값만 바꿔 조정할 수 있습니다.

- `CameraConfig.index` — 카메라를 직접 지정 (`None`이면 내장 카메라 자동 선택)
- `GestureConfig.extended_margin` — 손가락을 얼마나 확실히 펴야 인식할지 (키우면 떨림↓, 반응↓)
- `GestureConfig.stabilization_frames` — 모드 전환에 필요한 연속 프레임 수 (키우면 오인식↓, 반응↓)
- `GestureConfig.ema_alpha` — 포인터 움직임 부드러움
- `MediaPipeConfig.min_detection_confidence` / `min_tracking_confidence` — 손 인식 신뢰도

## 프로젝트 구조

모듈별 책임은 [`ARCHITECTURE.md`](ARCHITECTURE.md)를 참고하세요.

```
hand_tracking/
├── vision/       # 카메라 선택, MediaPipe 추적, 특징 추출
├── gestures/     # 제스처 데이터 모델 및 인식 로직
├── controllers/  # 제스처를 앱 전환 흐름으로 연결
├── system/       # macOS 키 입력 및 앱 제어
└── ui/           # 디버그 시각화
```

## 요구 사항

- macOS (앱 전환·카메라 선택에 AppKit/AVFoundation 사용)
- Python 3.12+
