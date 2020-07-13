import threading
# import time
# import random\

from zaber_stage import ZaberStage

if __name__ == "__main__":
    print("Starting from main.py")
    stages = []

    #class instantiation and setup
    for i in range(3):
        stages.append(ZaberStage(id=i))
    for stage in stages:
        stage.setup()

    # Home. Do we want each stage on a separate thread, or all stages on the same thread?
    stage_threads = []
    for stage in stages:
        st_thread = threading.Thread(target=stage.move)
        stage_threads.append(st_thread)

    print("Before starting threads.")

    for t in stage_threads:
        t.start()

    print("Right after starting threads.")

    for t in stage_threads:
        t.join()
    print("After all threads have finished.")
