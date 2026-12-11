# Progress Log — Smart Study Monitor

Daily progress for the Smart Study Monitor project.

- **Repository:** https://github.com/Puddingdualuoi/smart-study-monitor
- **Daily demo videos (Google Drive folder):** https://drive.google.com/drive/folders/1jBExROsdO6qBO0F_HUWaF7PNYXHh06rL?usp=drive_link
- **Commit history:** see the [Commits page](https://github.com/Puddingdualuoi/smart-study-monitor/commits/main)

## Summary

| Day | Date | Features | Status | Video |
|---|---|---|---|---|
| 1 | Tue 08/12/2026 | Project setup, main window, R1 | ✅ Done | `Day1: 8/12/2026` in the Drive folder |
| 2–3 | Wed 09/12 – Fri 11/12/2026 | R2, R3, R4, R5 | ✅ Done | `Day2-3: 10-11/12/2026` in the Drive folder |
| 3 | Fri 11/12/2026 | R6, R7 | 🟡 In progress | – |
| 4 | Fri 11/12/2026 | R8, R9, R10, README | ⬜ Planned | – |

## Required features

| # | Feature | Status | Day |
|---|---|---|---|
| R1 | Open image | ✅ | 1 |
| R2 | Detect on image | ✅ | 2–3 |
| R3 | Confidence slider | ✅ | 2–3 |
| R4 | Live camera | ✅ | 2–3 |
| R5 | FPS counter | ✅ | 2–3 |
| R6 | Phone alert | ⬜ | |
| R7 | Session stats | ⬜ | |
| R8 | Save sessions | ⬜ | |
| R9 | History screen | ⬜ | |
| R10 | Error handling | ⬜ | |

---

## Day 1 — Tue 08/12/2026

**Done**
- Set up the project: Git repository, Python 3.12 virtual environment, `requirements.txt` (PySide6, OpenCV, Ultralytics), `.gitignore`.
- Main window with three tabs (Monitor, History, Settings), minimum size 1000 × 650.
- **R1 – Open image:** file dialog for `.jpg` / `.png`, image shown in the Monitor tab, scaled to fit without distortion and rescaled when the window is resized.
- Invalid files (not an image) show a clear error message instead of crashing.

**Commits**
- `67a08c8` Set up project with venv, requirements and gitignore
- `32f5308` Add main window with three empty tabs
- `eb4d720` Fix monitor tab widget type and rename MainWindow
- `62f737c` Add open image with aspect ratio scaling

**Demo video:** opening three images, resizing the window, cancelling the dialog, opening an invalid file.

**Problems and fixes**
- `addTab` raised a `TypeError` because a class (`QWidget`) was passed instead of an object (`QWidget()`).
- `cv2.imread` cannot read file paths with Vietnamese characters on Windows, so images are read with `np.fromfile` + `cv2.imdecode`.
- `pip freeze > requirements.txt` in PowerShell saved the file as UTF-16; rewrote it as plain text.

**Next:** YOLO detector, bounding boxes and detection list (R2), confidence slider (R3).

---

## Day 2–3 — Wed 09/12 to Fri 11/12/2026

**Done**
- **R2 – Detect on image:** `Detector` class wraps YOLO (`yolo11n.pt`) and returns a plain list of `{cls, conf, box}`. Boxes and labels are drawn with one colour per class; line width and font size scale with the image size so labels stay readable on large phone photos. A list on the right shows every detected object.
- **R3 – Confidence slider:** slider from 0.10 to 0.90; moving it re-runs detection on the original image and hides objects below the threshold.
- **R4 – Live camera:** `CameraWorker` (`QThread`) reads the webcam, runs detection and sends each finished frame to the window through the `frame_ready` signal, so the window never freezes. Start / Stop buttons enable and disable correctly. Missing camera shows a clear message. Closing the window stops the thread and releases the camera first.
- **R5 – FPS counter:** counted in the worker and updated once per second (about 12–15 FPS on my laptop CPU).
- 11 test photos taken with my webcam in `test_images/`.

**Commits**
- `0a5e13f` Add YOLO detector class
- `58414a2` Draw detection boxes and labels
- `001599b` Scale box and label size to image size
- `a5b0e66` Show detections and object list on image
- `bd6ab33` Add confidence slider
- `6aa748d` Add live camera with worker thread
- `e8cc97c` Add FPS counter

**Demo video:** git log, opening three test photos, moving the slider from 0.10 to 0.90 (a hand is detected as "hot dog" at 0.10), live camera with FPS and a phone detected, moving the slider and maximising the window while the camera runs, Stop.

**Problems and fixes**
- Labels were almost invisible on 4000 px phone photos because the font size was fixed in pixels; now it scales with the image size.
- Race condition: pressing Stop while the webcam was still opening (about 8 s) could freeze the app, because `run()` set `running = True` after `stop()` had set it to `False`. Fixed by setting `running = True` as the first line of `run()`.
- Adding `stats` to the signal requires changing three places together: the `Signal(...)` declaration, `emit(...)`, and the slot parameters.

**Next:** FocusTracker state machine and alert sound (R6), session stats (R7).
