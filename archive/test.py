import threading
import time

class A():
    def __init__(self):
        self.lock = threading.Lock()
        self.threads = [threading.Thread(target=self.wait_and_print) for i in range(2)]
        for t in self.threads:
            t.start()

    def wait_and_print(self):
        with self.lock:
            time.sleep(2)
            print("waited and printed.")

if __name__ == "__main__":
    a = A()
