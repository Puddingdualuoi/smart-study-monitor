import time

NO_PERSON = "NO PERSON"
FOCUSED = "FOCUSED"
PHONE_SEEN = "PHONE SEEN"
ALERT = "ALERT"
PHONE_GRACE = 1.0

class FocusTracker:
    def __init__(self, alert_delay=10):
        self.alert_delay = alert_delay
        self.state = NO_PERSON
        self.phone_since = None
        self.last_phone_time = None
        
    def update(self, detections, now = None):
        if now is None:
            now = time.time()
        names = [d["cls"] for d in detections]
        has_person = "person" in names
        
        if "cell phone" in names:
            self.last_phone_time = now
        phone_recent = (self.last_phone_time is not None and now - self.last_phone_time <= PHONE_GRACE)
        if not has_person:
            self.state = NO_PERSON
            self.phone_since = None
        elif not phone_recent:
            self.state = FOCUSED
            self.phone_since = None
        else:
            if self.phone_since is None:
                self.phone_since = now
            if now - self.phone_since >= self.alert_delay:
                self.state = ALERT
            else:
                self.state = PHONE_SEEN
        return self.state
    
    