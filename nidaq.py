import nidaqmx.system
system = nidaqmx.system.System.local()
system.driver_version
# # DriverVersion(major_version=16L, minor_version=0L, update_version=0L)
# for device in system.devices:
# ...     print(device)
# ...
# Device(name=Dev1)
# Device(name=Dev2)
# Device(name=cDAQ1)
# import collections
# isinstance(system.devices, collections.Sequence)
# True
# device = system.devices['Dev1']
# device == nidaqmx.system.Device('Dev1')
# True
# isinstance(device.ai_physical_chans, collections.Sequence)
# True
# phys_chan = device.ai_physical_chans['ai0']
# phys_chan
# PhysicalChannel(name=Dev1/ai0)
# phys_chan == nidaqmx.system.PhysicalChannel('Dev1/ai0')
# True
# phys_chan.ai_term_cfgs
# [<TerminalConfiguration.RSE: 10083>, <TerminalConfiguration.NRSE: 10078>, <TerminalConfiguration.DIFFERENTIAL: 10106>]
# from enum import Enum
# isinstance(phys_chan.ai_term_cfgs[0], Enum)
