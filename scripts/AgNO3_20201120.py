def spray_script(self):
    # this script draws 100uL from 3 different 96 well plate locations and sprays it on 3 glass slides, rinsing between draws
    run = 1  # increment by 1 each time
    all_passes = [3, 4, 5, 6]
    all_flowrates = [0.001, 0.0015, 0.002, 0.0025, 0.003]
    count = 1
    num_passes = 0  # dummy var
    flowrate = 0  # dummy var
    for i in all_passes:
       for j in all_flowrates:
           num_passes = i
           flowrate = j
           if count == run:
               break
           count = count + 1
       else:
           continue
       break
    print([run, num_passes, flowrate])
    # define pattern parameters
    len = 30            # the length of the pattern in mm
    width = 12          # the width of the pattern in mm
    #num_passes = 4      # the number of spray passes
    dx = width/num_passes  # the incremental distance between each spray pass in mm
    # define spray parameters
    volume = 40 # amount of fluid deposited
    #flowrate = 0.001   # the flow rate of spray in mL/s
    t = volume/flowrate/num_passes/1000  # the amount of time sprayed per pass in seconds
    h = 15              # height above sample in mm
    power = 0.6          # power of ultrasonic generator in W
    air_pressure = 4    # manual adjustment of air pressure in the nozzle in psi (as read manually by the gauge)
    # define 96 well plate indexing
    if run/10 < 1:
       x_index = 0
       y_index = run-1
    else:
       x_index = 3
       y_index = run-11
    # set up script
    cavro = self._controllers["cavro"]
    ard = self._controllers["arduino"]
    slide_locs = spraycoater_maps["slide_corners"]
    rinse_loc = spraycoater_maps["sample_trays"][5]
    sponge_loc = Point({
       "x": 40,  # column 6
       "y": -240,
       "z": -75,
       "z1": 0,
       "z2": -71}, units="mm")
    well1 = Point({  # H12
       "x": 98,  # column 6
       "y": -164,
       "z": -75,
       "z1": 0,
       "z2": -100}, units="mm")
    dx_well = Point({  # space between wells
       "x": 9}, units="mm")
    dy_well = Point({  # space between wells
       "y": 9}, units="mm")
    up = Point({  # upwards motion
       "z": 20}, units="mm")
    # pattern coordinates from the top left of the slide
    pattern_width = dx*num_passes
    pattern_startx = 12.7 - pattern_width/2 #half the width of the slide minus half the pattern width
    pattern_starty = 6
    # begin movement by rinsing
    self.load_new_solvent(waste_num=5, num_flushes=1)
    self.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
    # draw from h2o vial so there is now ~1.5mL in
    cavro.load_solvent(0, 0.5, "mL", return_after=True)
    # rinse 0.5 mL
    self.mist(0.5, "mL", speed=0.3, return_after=False, wait=True)
    # move to 96 well plate positions
    i = 0
    for slide_loc in slide_locs:
        #  wipe off tip on sponge
        self.nozzle.move_to(point=sponge_loc, safe=True, wait_until_idle=True)
        # create 25uL air gap with backing solvent
        self.nozzle.move_to(point=sponge_loc+up, safe=False, wait_until_idle=False)
        self.draw_nozzle(0.025, "mL", stay_retracted=True)
        # move to 96 well plate positions
        well_loc = well1 + x_index*dx_well + y_index*dy_well + i*dx_well
        self.nozzle.move_to(point=well_loc+up, safe=True, wait_until_idle=True)
        ard.set_low(id=arduino_digital_device_to_id["nozzle_solenoid"])
        self.nozzle.move_to(point=well_loc, safe=False, wait_until_idle=True)
        self.draw_nozzle(0.08, "mL")
        # move to slide location
        spray_loc = slide_loc
        spray_loc.p["x"] = spray_loc.p["x"] + pattern_startx/10
        spray_loc.p["y"] = spray_loc.p["y"] - pattern_starty/10
        spray_loc.p["z2"] = (79-h)/-10
        self.nozzle.move_to(point=spray_loc, safe=True, wait_until_idle=True)
        # now at top centre of slide, begin dispense.
        ard.set_low(id=arduino_digital_device_to_id["air_solenoid"])
        self.linear_pattern_spray(len, dx, num_passes, t, flowrate)
        ard.set_high(id=arduino_digital_device_to_id["air_solenoid"])
        # finished dispensing. Go to rinse location
        self.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
        # draw from h2o vial so there is now ~1.5mL in
        cavro.load_solvent(0, 0.5, "mL", return_after=True)
        #  rinse 0.5 mL
        self.mist(0.5, "mL", speed=0.3, return_after=False, wait=True)
        #  wipe off tip on sponge
        self.nozzle.move_to(point=sponge_loc, safe=True, wait_until_idle=True)
        #  create 25uL air gap with backing solvent
        self.nozzle.move_to(point=sponge_loc+up, safe=False, wait_until_idle=False)
        self.draw_nozzle(0.02, "mL", stay_retracted=True)
        i = i+1
