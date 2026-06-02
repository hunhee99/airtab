# Project Structure

## Entry Point
- `main.py`
  - Runs the packaged application only.

## Package Layout
- `hand_tracking/app.py`
  - Main runtime loop and top-level wiring.
- `hand_tracking/config.py`
  - Centralized configuration grouped by domain.
- `hand_tracking/vision/`
  - Camera selection, MediaPipe tracking, and landmark-to-feature extraction.
  - `camera.py` picks the Mac's built-in camera (avoids the iPhone/Continuity camera).
- `hand_tracking/gestures/`
  - Gesture data models and gesture detection logic.
- `hand_tracking/controllers/`
  - High-level interaction flows that translate gestures into product behavior.
- `hand_tracking/system/`
  - macOS-facing automation and system actions.
- `hand_tracking/ui/`
  - Debug and visualization code only.

## Where To Change Things
- Force a specific camera (or fix the iPhone-camera issue):
  - `hand_tracking/config.py` (`CameraConfig`) and `hand_tracking/vision/camera.py`
- Tune recognition stability (margin / debounce / smoothing):
  - `hand_tracking/config.py` (`GestureConfig`)
- Add a new landmark-derived value:
  - `hand_tracking/vision/feature_extractor.py`
- Add or modify a gesture pose:
  - `hand_tracking/gestures/engine.py`
- Change how a gesture drives app behavior:
  - `hand_tracking/controllers/`
- Change actual macOS key or app control behavior:
  - `hand_tracking/system/actions.py`
- Change debug drawing:
  - `hand_tracking/ui/debug_overlay.py`

## Refactor Goal
- Keep gesture recognition independent from macOS control.
- Keep UI/debug code independent from gesture logic.
- Keep the main loop thin so new features plug in without touching everything.
