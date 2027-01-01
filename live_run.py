
import time
import math
import entry_class
import winsound
import feed_drop_detect
import sys

from ultralytics import YOLO
detection_model = YOLO("best.pt")


INTERVAL= 1000
COOLDOWN_INTERVAL = 5000


def millis():
    return int(time.monotonic()*1000)


entry_list = []
MAX_DIST_RATIO = 1.0
MIN_SIZE_RATIO = 0.6  
MAX_SIZE_RATIO = 1.6

def remove_old_entries(now):
    old_entry_indexes = []
    
    for i, e in enumerate(entry_list):
        if now-e.time>=1500:
            old_entry_indexes.append(i)

    for i in reversed(old_entry_indexes):
        del entry_list[i]


def find_closest_match(box):

    min_dist = float('inf')
    target_index = -1
    for i, e in enumerate(entry_list):
        dx = box.cx - e.cx
        dy = box.cy - e.cy
        distance = math.hypot(dx, dy)

        dist_ratio   = distance / e.w
        width_ratio  = box.w / e.w
        height_ratio = box.h / e.h

        if (dist_ratio<=MAX_DIST_RATIO and
             MIN_SIZE_RATIO<=width_ratio<=MAX_SIZE_RATIO and 
             MIN_SIZE_RATIO<=height_ratio<=MAX_SIZE_RATIO):

                if dist_ratio<min_dist:
                    min_dist = dist_ratio
                    target_index = i


    if target_index == -1:
        entry_list.append(box)
        return 0
    else:
        entry_list[target_index].update_entry(box.time, box.cx, box.cy, box.w, box.h) #updates the object
        
        if (entry_list[target_index].streak>=3 and entry_list[target_index].alerted is False):
            entry_list[target_index].mark_entry()
            return 1
        else:
            return 0
                
def add_boxes(now,boxes):
    remove_old_entries(now)
    sum = 0
    for box in boxes:
        cx, cy, w, h = box.xywh[0].tolist()
        box_object = entry_class.Entry_Class(now,cx, cy, w, h)
        sum+=find_closest_match(box_object)

    if sum>0:
        return True
    else:
        return False

results = detection_model(1, imgsz=960,show= True, stream = True, save = True, save_crop = True,
                           project = "C:/Users/bhaga/Projects/Red Light Camera Project/runs", name = "inference", exist_ok=True )

cooldown = False
cooldown_start = 0

monitor = feed_drop_detect.FeedMonitor()
try:

    for r in results:
        curr = millis()
        if cooldown and curr - cooldown_start >= COOLDOWN_INTERVAL:
            cooldown = False

        monitor.update(r.orig_img)
        confirmed = add_boxes(curr, r.boxes)   # always runs

        if confirmed and not cooldown:
            winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS | winsound.SND_ASYNC)
            print("Sign Detected", flush=True)
            cooldown = True
            cooldown_start = curr

except KeyboardInterrupt:
    print("Stopping: camera feed lost")
            
finally:
    monitor.stop()