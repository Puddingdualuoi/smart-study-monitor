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
        self.last_update = None
        self.total_sec = 0.0
        self.focused_sec = 0.0
        self.phone_sec = 0.0
        self.alerts = 0
        
    def update(self, detections, now = None):
        if now is None:
            now = time.time()
        prev = self.state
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
        if self.state == ALERT and prev != ALERT:
            self.alerts +=1
        if self.last_update is not None:
            dt = now - self.last_update
            self.total_sec +=dt
            if prev == FOCUSED:
                self.focused_sec += dt                 
            elif prev in (PHONE_SEEN, ALERT):
                self.phone_sec+= dt          
        self.last_update = now
        return self.state
    
    