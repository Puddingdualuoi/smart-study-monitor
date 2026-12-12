# Smart Study Monitor

A desktop app that watches my study desk through the webcam. It uses YOLO to detect people and phones. If I hold my phone for too long, the app turns red and plays a sound. Every study session is saved, so I can look back at how focused I was.

![Monitor tab during an alert](screenshots/monitor-alert.png)

## Features

- Open a photo and detect the objects in it
- Change the confidence threshold with a slider (0.10 to 0.90)
- Live webcam detection with an FPS counter
- Status card: **FOCUSED** (green), **PHONE SEEN** (yellow), **ALERT** (red), **NO PERSON** (grey)
- Alert sound when a person and a phone are seen together for more than 10 seconds (can be changed in Settings)
- Session stats: total time, focused time, phone time, number of alerts
- History of past sessions, with Refresh and Delete
- Clear error messages when the camera, the model file or an image cannot be opened

| History | Settings |
|---|---|
| ![History tab](screenshots/history.png) | ![Settings tab](screenshots/settings.png) |

## Install

You need Windows, **Python 3.12** and a webcam.

```powershell
git clone https://github.com/Puddingdualuoi/smart-study-monitor.git
cd smart-study-monitor
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```powershell
python main.py
```

The first run needs an internet connection, because the model file `yolo11n.pt` (about 5 MB) is downloaded automatically.

## How to use

1. **Monitor tab:** click **Open image** to check a photo, or **Start camera** to begin a study session. Click **Stop** to end the session and save it.
2. **History tab:** see past sessions, newest first. Select a row and click **Delete** to remove it.
3. **Settings tab:** change the alert delay, camera index, model file and sound, then click **Save**. Restart the app after changing the model file.

## Project structure

| File | Job |
|---|---|
| `main.py` | Starts the app |
| `app/main_window.py` | The window and its three tabs |
| `app/camera_worker.py` | Reads the webcam and runs detection in a separate thread |
| `app/detector.py` | Wraps the YOLO model |
| `app/focus_tracker.py` | State machine that decides the status and counts time |
| `app/database.py` | Saves, loads and deletes sessions in SQLite (`data.db`) |
| `app/settings.py` | Loads and saves `settings.json` |
| `app/utils.py` | Image conversion, drawing boxes, time format |

## What I learned

- **The hardest part was going from a still image to the live camera (R4).** With a photo, detection runs once. With the camera, it has to run again and again for every frame while the window keeps working.
- **The camera needs its own thread.** If reading the webcam and running YOLO happened in the main thread, the window would freeze and the buttons would not respond. So `CameraWorker` does this work in a separate thread and sends each finished frame to the window with a signal.
- **The mistake I made most often was forgetting `()`.** `QWidget` is only the class, but `QWidget()` creates an object. `self.stop_camera` only names the function, but `self.stop_camera()` runs it. The second case is harder to find because Python shows no error.

## Progress log

See [PROGRESS.md](PROGRESS.md) for what I did each day.
