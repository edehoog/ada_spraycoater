import time

def test_func(SCController):
    print("testing")
    SCController.nozzle.extend()
    time.sleep(1)
    SCController.nozzle.retract()
