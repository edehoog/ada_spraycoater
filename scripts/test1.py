import time

def test_script(sc):
    print("TEST1")
    sc.nozzle.extend()
    time.sleep(1)
    sc.nozzle.retract()
