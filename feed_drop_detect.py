import threading
import numpy
import time
import _thread


class FeedMonitor:
    def __init__(self):
        self.latest = None
        self.thread = threading.Thread(target = self.watch , daemon = True)
        self.running = True
        self.max_miss = 5
        self.counter = 0
        self.thread.start() #Always comes at the end
    def watch(self):

        last_image = None 
        
        while self.running:

            if self.counter == self.max_miss:
                 _thread.interrupt_main()

            elif last_image is None:
                 last_image = self.latest
          #Not the best way to check for the actual image similarity just using it detecting disconnected cameras image prompts
            elif numpy.array_equal(self.latest, last_image):
                 self.counter += 1
                 print("Your camera dont work big boy")

            else:
                 print("its working")
                 last_image = self.latest
                 self.counter = 0

            time.sleep(5)


    def update(self, image):
            self.latest = image


    def stop(self):
         self.running = False
    