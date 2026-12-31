class Entry_Class:
    def __init__(self, now, cx, cy, w, h):
        self.time = now
        self.streak = 1
        self.cx = cx
        self.cy = cy
        self.w = w
        self.h = h
        self.alerted = False

    def update_entry(self, now, cx, cy, w, h):
        self.time = now
        self.streak += 1
        self.cx = cx
        self.cy = cy
        self.w = w
        self.h = h

    def mark_entry(self):
        self.alerted = True