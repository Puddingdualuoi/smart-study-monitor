import json

SETTINGS_PATH = "settings.json"
DEFAULT_SETTINGS = {
    "alert_delay": 10,
    "camera_index": 0,
    "model_path": "yolo11n.pt",
    "sound_on": True,
}


def load_settings(path=SETTINGS_PATH):
    settings = DEFAULT_SETTINGS.copy()
    try:
        with open(path, encoding="utf-8") as file:
            settings.update(json.load(file))
    except (OSError, ValueError):
        pass
    return settings


def save_settings(settings, path=SETTINGS_PATH):
    with open(path, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)
