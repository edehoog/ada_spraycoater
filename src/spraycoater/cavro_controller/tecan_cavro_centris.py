from north_devices.pumps.tecan_cavro import TecanCavro
from typing import Optional
from ftdi_serial import Serial
try:
    from src.spraycoater.tools.dicts_lists import cavro_port_code as port_code
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import cavro_port_code as port_code

VALVE_NONE = 0  # NoVlv
VALVE_3_PORT = 1  # 3-way
VALVE_4_PORT = 2  # 4-way
VALVE_3_PORT_DIST = 11  # 3dist
# VALVE_T = 5  # T-Vlv
# VALVE_6_PORT_DIST = 7  # 6dist
VALVE_9_PORT_DIST = 8  # 9dist
VALVE_DUAL_LOOP = 9  # 2loop

BAUD_9600 = 41
BAUD_38400 = 47

class TecanCavroCentris(TecanCavro):
    def __init__(self, serial: Serial, address: int, syringe_volume_ml: float=1.0, counts_per_stroke: int=3000, velocity_scale: float=1.0,
                 velocity_counts: int=1400, dead_volume: int=50, total_valve_positions: int=3, distribution_valve: bool=True,
                 slope_code: int=14, wait_timeout: Optional[float]=3600):
        TecanCavro.__init__(self, serial, address, syringe_volume_ml, counts_per_stroke, velocity_scale,
                 velocity_counts, dead_volume, total_valve_positions, distribution_valve,
                 slope_code, wait_timeout)

    def home(self, wait: bool=True, batch: bool=False, valve_position: str='Z', attempts=20):
        """
        Home the pump and/or valves

        :param home_plunger: [Optional] Home the plunger if True, defaults to True
        :param home_valves: [Optional] Home the valves if True, defaults to True
        :param wait: [Optional] Wait for homing to finish if True, defaults to True
        :param batch: [Optional] Send as a batch command if True, defaults to False
        :param valve_position: [Optional] Valve position to home to, defaults to "Z" (clockwise)
        """
        for i in range(attempts):
            try:
                self.command_request("Z", batch=False)
                if wait:
                    self.wait_for_ready()
                return
            except Exception as e:
                print(e)
                print(f"Trying again, {attempts-1-i} attempts remaining")



        # self.command_request("Z", batch=False)
        # if wait:
        #     self.wait_for_ready()
        # print("Init valve")
        # self.command_request("w", batch=False)
        # if wait:
        #     self.wait_for_ready()
        # print("Init plunger")
        # self.command_request("W", batch=False)
        # if wait:
        #     self.wait_for_ready()

    @property
    def valve_position(self) -> int:
        """ Get the current valve position """
        pos_str = self.command_request('?20').decode("utf-8")
        if pos_str.isdigit():
            return int(pos_str)
        else:
            return port_code[pos_str]
        # return int(self.command_request('?20').decode("utf-8"))
        # return int(self.command_request('?20'))

    @property
    def velocity_counts(self) -> int:
        """ Get the default velocity in counts / s """
        return int(float(self.command_request('?7')))
