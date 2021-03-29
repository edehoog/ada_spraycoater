from north_devices.pumps.tecan_cavro import TecanCavro, \
                                            TecanCavroInvalidSpeedError, \
                                            TecanCavroDeviceError, \
                                            TecanCavroInvalidPositionError
from typing import Optional
from ftdi_serial import Serial
from north_utils.motion import ml_to_counts, counts_to_ml
try:
    from src.spraycoater.tools.dicts_lists import cavro_port_code as port_code
except ModuleNotFoundError as e:
    from spraycoater.tools.dicts_lists import cavro_port_code as port_code
import logging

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

logger = logging.getLogger(__name__)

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
                logging.info(e)
                logging.info(f"Trying again, {attempts-1-i} attempts remaining")

    def speed(self, velocity_ml: Optional[float]=None, velocity_counts: Optional[int]=None):
        """
        Change the default velocity

        :param velocity_ml: [Optional] The new velocity in mL / s
        :param velocity_counts: [Optional] The new velocity in counts / s
        """
        # velocity = self.ml_min_to_counts(velocity_ml, velocity_counts, self.counts_per_ml)
        velocity = ml_to_counts(velocity_ml, self.counts_per_ml)

        if velocity is None:
            raise TecanCavroInvalidSpeedError(f'One of `velocity_ml` or `velocity_counts` required')

        try:
            self.command_request('V', [int(velocity * self.velocity_scale)])
        except TecanCavroDeviceError as err:
            if err.status == TecanCavroDeviceError.INVALID_OPERAND:
                raise TecanCavroInvalidPositionError(f'Invalid velocity: {velocity_ml or velocity_counts}')
            else:
                raise err

        self._velocity_counts = velocity


    @property
    def valve_position(self) -> int:
        """ Get the current valve position """
        pos_str = self.command_request('?20').decode("utf-8")
        if pos_str.isdigit():
            return int(pos_str)
        else:
            return port_code[pos_str]

    @property
    def velocity_counts(self) -> int:
        """ Get the default velocity in counts / s """
        return int(float(self.command_request('?7')))
