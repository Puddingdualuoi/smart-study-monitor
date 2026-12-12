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
| 4 | Fri 11/12/2026 | R6, R7 | ✅ Done | – |
| 5 | Sat 12/12/2026 | R8, R9, R10, Settings tab, README | ✅ Done | – |
| 6 | Sun 13/12/2026 | Final 5-minute demo video | ⬜ Planned | – |

## Required features

| # | Feature | Status | Day |
|---|---|---|---|
| R1 | Open image | ✅ | 1 |
| R2 | Detect on image | ✅ | 2–3 |
| R3 | Confidence slider | ✅ | 2–3 |
| R4 | Live camera | ✅ | 2–3 |
| R5 | FPS counter | ✅ | 2–3 |
| R6 | Phone alert | ✅ | 4 |
| R7 | Session stats | ✅ | 4 |
| R8 | Save sessions | ✅ | 5 |
| R9 | History screen | ✅ | 5 |
| R10 | Error handling | ✅ | 5 |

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

---

## Day 4 — Fri 11/12/2026

**Done**
- **R6 – Phone alert:** `FocusTracker` is a state machine with four states: FOCUSED (green), PHONE SEEN (yellow), ALERT (red) and NO PERSON (grey). When a person and a phone are seen together for 10 seconds, the status card turns red and a sound plays until the alert ends or the camera stops. A 1-second grace period stops one missed detection from resetting the timer.
- **R7 – Session stats:** total time, focused time, phone time and number of alerts, updated live in the Monitor tab.

**Commits**
- `6b7efa4` Add focus state machine, status card and alert sound
- `c5765c3` Add session stats

**Problems and fixes**
- `dt = now = self.last_update` (typed `=` instead of `-`) gave wrong times without any error message. Found it by testing the tracker with fake timestamps.
- A wrong folder name (`asset` instead of `assets`) made the alert silent, because Qt does not raise an error for a missing sound file.

---

## Day 5 — Sat 12/12/2026

**Done**
- **R8 – Save sessions:** the `Database` class saves each session to SQLite (`data.db`) when the camera stops. Closing the window while the camera runs also saves the session. All values are passed with `?` placeholders.
- **R9 – History screen:** table with date, start time, duration, focused %, phone time and alerts, newest first. It refreshes after every saved session and has a Refresh button. Delete asks for confirmation first.
- **Settings tab:** alert delay, camera index, model file and sound on/off, saved to `settings.json` and loaded when the app starts.
- **R10 – Error handling:** a clear message when the camera is not found, the camera stops sending images, the model file cannot be loaded, or a file is not an image. Without a model the app still opens, so the settings can be corrected.
- `README.md` with install steps, usage and screenshots.

**Commits**
- `0d354ca` Save sessions to SQLite
- `1f1d4ee` Add session history tab
- `75b2b31` Add settings load and save
- `12f1c85` Add settings tab
- `94c4ed4` Add error handling for model and camera
- `d5f3cba` Ignore late frames after stop and fix placeholder color
- `1b87ce0` Add README with screenshots

**Problems and fixes**
- The History table was squeezed into a corner because the layout code was pasted twice. A widget can only have one main layout, so I removed the duplicate.
- After deleting a row, Qt selected the next row by itself, so a second click on Delete could remove the wrong session. Fixed by clearing the selection after each reload.
- After Stop, the status card could still show FOCUSED, and the alert sound could start again, because the last frame was still waiting in the signal queue. `on_frame_ready` now ignores frames when there is no running worker.

**Next:** record the final 5-minute demo video.
