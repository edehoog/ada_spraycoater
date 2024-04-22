from src.spraycoater.spraycoater_controller import spraycoater_maps

def spray_script(SCController):
    # run this script when restarting the spraycoater after significant time away.
    # Gets rid of any air bubbles in the tubing
    num_rinses = 2
    waste_loc = 3

    motors = SCController._controllers["motors"]
    motors.home_all_axes()
    rinse_loc = spraycoater_maps["sample_trays"][waste_loc]
    cavro = SCController._controllers["cavro"]

    SCController.nozzle.move_to(point=rinse_loc, safe=True, wait_until_idle=True)
    # home pumps
    cavro.home(0)

    for i in range(num_rinses):
        # load 0.5mL water from solvent vial
        cavro.load_solvent(0, 0.5, "mL", return_after=True)
        # dispense all
        SCController._mist(0.5, "mL", speed=0.3, generator_power=50)

    cavro.load_solvent(0, 1, "mL", return_after=True)
    motors.home_all_axes()
    print("reloaded")
