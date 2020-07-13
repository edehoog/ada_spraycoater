#Zaber imports
from zaber_motion import Library
from zaber_motion.ascii import Connection
import random
import time

#Store the device database info the offline use.
Library.enable_device_db_store()

'''
Zaber stages used:
X-LRQ450DP-E01C - 450mm travel,
'''

class ZaberStage():
    def __init__(self, id=0):
        #Constructor for Zaber stage.
        #Things that likely need to be taken care of:
        #Setting ID (X, Y, or Z stage?)
        #Setting max speeds, physical limits?
        #Setting up communications parameters (serial port, baud rate, parity, etc.)
        #Provide home coordinate.

        self.id = id

    def setup(self):
        #setup method for Zaber stage.
        #Things that need to be taken care of here:
        #Connect with stage using parameters from __init__
        #Use communication method to set max_speed, limits on Zaber controller
        pass

    def home(self):
        #Move the stage to a known location.
        #Move towards a limit switch?
        #Move a little, and use encoder data to find location?
        pass

    def is_idle(self):
        pass

    def move(self):
        #Temporarily simulate moving by sleeping anywhere from 0 to 2 seconds.
        rand_time = random.randint(1,3)
        time.sleep(rand_time)
        print("Stage {} move took {} seconds".format(self.id, rand_time))
        pass
