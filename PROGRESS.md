# Progress Log — Smart Study Monitor

Daily progress for the Smart Study Monitor project.

- **Repository:** https://github.com/Puddingdualuoi/smart-study-monitor
- **Daily demo videos (Google Drive folder):** https://drive.google.com/drive/folders/1jBExROsdO6qBO0F_HUWaF7PNYXHh06rL?usp=drive_link
- **Commit history:** see the [Commits page](https://github.com/Puddingdualuoi/smart-study-monitor/commits/main)

## Summary

| Day | Date | Features | Status | Video |
|---|---|---|---|---|
| 1 | Tue 08/12/2026 | Project setup, main window, R1 | ✅ Done | `Day1: 8/12/2026` in the Drive folder |
| 2 | Wed 09/12/2026 | R2, R3, R4, R5 | ⬜ Planned | – |
| 3 | Thu 10/12/2026 | R6, R7 | ⬜ Planned | – |
| 4 | Fri 11/12/2026 | R8, R9, R10, README | ⬜ Planned | – |

## Required features

| # | Feature | Status | Day |
|---|---|---|---|
| R1 | Open image | ✅ | 1 |
| R2 | Detect on image | ⬜ | |
| R3 | Confidence slider | ⬜ | |
| R4 | Live camera | ⬜ | |
| R5 | FPS counter | ⬜ | |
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
