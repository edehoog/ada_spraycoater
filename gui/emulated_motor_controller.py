class EmulatedMotorController():
    def __init__(self, num_devices=0, num_axes=0):
        self.num_devices = num_devices
        self.num_axes = num_axes

    def move(self, id, distance, units):
        #something that makes the stage move forward
        print("EmulatedMotorController::move()")
        print("id={}, distance={}, units={}".format(id, distance, units))

    def jog(self, id, speed, units):
        print("EmulatedMotorController::jog()")
        print("id={}, speed={}, units={}".format(id, speed, units))

    def get_num_axes(self):
        return self.num_axes
