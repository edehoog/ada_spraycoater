# Spraycoater

Repo for the initial setup and workings of the AdaMEA spraycoater.
Initial vision is to have the nozzle mounted onto a 2-link telescoping Z stage, all of which is mounted to an XY stage from above.
The nozzle will be able to position itself (*within an enclosure?*) above a substrate, and deposit material on the substrate.

## Check your equipment:
* Multiple Zaber stages:

| Stage Part # | Max Travel | Max Speed | Steps per rev. | Distance per rev. | Link |
|--------------|------------|-----------|----------------|-------------------|------|
|X-LRQ450DP-E01C|450mm|840mm/s|200|25.4mm|[link](https://www.zaber.com/products/linear-stages/X-LRQ-EC/details/X-LRQ450DP-E01C)|
|X-LRQ600DP-E01C|600mm|840mm/s|200|25.4mm|[link](https://www.zaber.com/products/linear-stages/X-LRQ-EC/details/X-LRQ600DP-E01C)|
|X-LRQ075DP-E01C|75mm |840mm/s|200|25.4mm|[link](https://www.zaber.com/products/linear-stages/X-LRQ-EC/details/X-LRQ075DP-E01C)|
|LSM100B-E03T4|101.6mm|104mm/s|200|2.4384mm| [link](https://www.zaber.com/products/linear-stages/LSM-E/noAD/details/LSM100B-E03T4)|
|X-MCB2 (X-series controller)| n/a | n/a | n/a | n/a | [link](https://www.zaber.com/products/controllers-joysticks/X-MCB2/details/X-MCB2)|

Refer to [here](https://www.zaber.com/id-mapping?fw=7.12) for peripheral IDs that should be set during first-time setup.

* Piezoelectric nozzle
* Ultrasonic broadband piezo signal generator
* Syringe pump
* Hot plate

<!-- Markdown test for anchors: [click here](#deployment) -->
## Getting Started

Work-in-progress. This section should provide details on how to set up each part of the system. See [the deployment section](#deployment) for notes on how to deploy the project on a live system.

### Prerequisites

Add a bit about installing Python 3, and probably an IDE as well for Windows systems. The lab seems to use PyCharm already on some machines.
Some others might prefer to use a different IDE/editor, and run the scripts from command line. Choice is yours.

```
Windows install instructions:
TODO

Other install instructions:
TODO
```

### Installing

#### Installing pip3
On Ubuntu:
```
sudo apt update
sudo apt install python3-pip
```
Then check the installation with:
```
pip3 --version
```

#### Install Zaber libraries:
```
pip3 install --user zaber-motion

```

Add in an example for how to get the stages to move, as a check that everything was done correctly.

## Running the tests

Add in some sanity check routine to make sure that each component works.
Maybe some movement pattern that will check if all stages are working correctly?

### Break down into end to end tests

Explain what these tests do and why

```
Give an example
```

## Deployment

>TODO: Will need to fill this out after setting up lab spraycoater PC, and after getting initial setup done with Zaber stages.

## Ideas list:

* ~~Create a GUI, may be useful for system diagnosis? Will definitely help get stages coordinated and set up.~~
* ~~Autodetect devices.~~
* ~~Emulated motor controller for GUI functionality testing.~~
* ~~Speed configuration widget.~~
* ~~Tabbed pages.~~
* ~~Unit selection.~~
* ~~Save/load current state.~~
* ~~Hot plate integration.~~
* ~~Threaded serial communication to not hold the GUI for extended periods of time.~~
* ~~Add in positional tracking to the GUI.~~
* Before starting main GUI, ask user to match the controllers to their respective serial ports.
* Consider porting the TKinter GUI over to PyQt5, so that we have a unified GUI framework in the lab.
* Move save/load to menubar options.

##Just for me:
```
git ls-files | grep "\.py$" | xargs wc -l

```
Will list all .py files and print the number of lines of code in each.

## Authors

* **Nathan Chiu** - *Initial work*
