class EmulatedMotorController():
    def __init__(self, num_devices=0, num_axes=0):
        self.num_devices = num_devices
        self.num_axes = num_axes

    def move_relative(self, id, distance, units, wait_until_idle=False):
        #something that makes the stage move forward
        print("EmulatedMotorController::move()")
        print("id={}, distance={}, units={}".format(id, distance, units, wait_until_idle))

    def jog(self, id, speed, units, wait_until_idle=False):
        print("EmulatedMotorController::jog()")
        print("id={}, speed={}, units={}".format(id, speed, units, wait_until_idle))

    def get_num_axes(self):
        return self.num_axes

    def move_absolute(self, id, location, units, wait_until_idle=False):
        print("MotorController::move_absolute()")
        print("id={}, location={}, units={}".format(id, location, units, wait_until_idle))

    def stop(self, id):
        print("MotorController::stop()")
        print("id={}".format(id))
