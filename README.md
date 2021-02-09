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
* Arduino
    * In the lab we use the Arduino DUE, with a relay module on pins 22-29 inclusive.
* Ultrasonic broadband piezo signal generator
* TECAN syringe pumps
* Hot plate
    * Here we use the [Torrey Pines Scientific HP60](https://torreypinesscientific.com/product/digital-programmable-hot-plate/).
    * Features include:
        * RS232 serial communication
        * Programmable temperature, ramp rate, timer.
        * Up to 450 deg C plate temperatures advertised.

<!-- Markdown test for anchors: [click here](#deployment) -->
## Getting Started

Work-in-progress. This section should provide details on how to set up each part of the system. See [the deployment section](#deployment) for notes on how to deploy the project on a live system.

### Prerequisites

Add a bit about installing Python 3, and probably an IDE as well for Windows systems. The lab seems to use PyCharm already on some machines.
Some others might prefer to use a different IDE/editor, and run the scripts from command line. Choice is yours.

**On Windows**:

PyCharm can be downloaded from [here](https://www.jetbrains.com/pycharm/download/#section=windows).
PyCharm installs Python, so you won't have to explicitly install it yourself unless you want to use a different IDE.

**On Ubuntu:**

Python comes pre-installed on Ubuntu. If you're looking for an IDE and aren't already a vim-head, I recommend [Atom](https://atom.io/).

### Installing
Set up your virtual environment if you wish.

#### TL;DR
```
pygame
PyQt5=5.15.0
PyQt5-sip=12.8.0
ftdi-serial=0.1.9
nidaqmx=0.5.7
north_devices=0.3.5
north_utils=0.0.13
pyqtgraph=0.11.0
pyserial=3.4
zaber-motion=1.4.4
zaber-motion-bindings-windows=1.4.4
```

Use the `requirements.txt` file to install all the dependencies using pip.
On Linux this is:
```
pip install -r requirements.txt
```
PyCharm can also do it as a context action within `requirements.txt`.
If all else fails, install each of the above packages by hand.



#### Installing Arduino IDE
**Platform Independent:**
Visit [the Arduino software page](https://www.arduino.cc/en/Main/Software), download the IDE, and install it.

**Ubuntu users:** don't install the one from PPAs, the official page has the most up to date software.

#### Installing pip3
**On Windows:**

Dependencies will be installed through PyCharm, skip installing pip3.
If you want to use a different IDE, you're on your own.

**On Ubuntu:**
```
sudo apt update
sudo apt install python3-pip
```
Then check the installation with:
```
pip3 --version
```

#### Install PySerial for serial communications
**On Windows:**

Navigate to `File>Settings>Project>Project Interpreter`.
Click the "+" button right side, and search for `pyserial`, and install the package.

**On Ubuntu:**

```
pip3 install pyserial
```

#### Install PyQt5
**On Windows:**
Navigate as in the [Pyserial installation step](#install-pyserial-for-serial-communications) and search for `PyQt5`, `pyqtgraph`.

**On Ubuntu**
```
pip3 install pyqt5
pip3 install pyqt5-dev-tools
```

#### Install matplotlib
**On Windows:**
Navigate as in the [Pyserial installation step](#install-pyserial-for-serial-communications) and search for `matplotlib`.

**On Ubuntu:**
It's already installed by default.

#### Install Zaber libraries:
**On Windows:**

Navigate as in the [Pyserial installation step](#install-pyserial-for-serial-communications) and search for `zaber-motion` and `zaber-motion-bindings-windows`.

**On Ubuntu:**

```
pip3 install zaber-motion
```
Add in an example for how to get the stages to move, as a check that everything was done correctly.

#### Install NI-DAQmx
**On Windows:**

Click [here](https://www.ni.com/en-ca/support/downloads/drivers/download.ni-daqmx.html) to visit National Instrument's NI-DAQmx download page and install NI-DAQmx and the associated toolchain.
Then, navigate as in the [Pyserial installation step](#install-pyserial-for-serial-communications) and search for `nidaqmx`.
The Python package relies on the Windows libraries the Windows installation.

**On Ubuntu:**

People have had varying success with NI-DAQmx on anything more recent than Ubuntu 10.04, so much so that it can be considered unsupported for Linux systems.
Maybe one day they'll get their head in the game.
Until then, you can aim your complaints at their [official support page](https://www.ni.com/en-ca/support.html).

## Running the tests

For simply checking if each item works, you can use the test sequences found in SpraycoaterController.

### The tests:

#### Nozzle test

This tests the extension and retraction capabilities of the nozzle, as well as motor access of the nozzle object.
TODO: piezoelectric generator.

#### Hot plate test

Turns the hot plate to 25 degrees, with a 20 second timer.
When the timer expires, the hot plate will begin to beep.
The hot plate is then activated again, at a 20 degree setpoint, and stopped after 5 seconds.

**SOUND WARNING - the hot plate will continue to beep at an annoying pitch and rate until manual intervention.**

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
* ~~Condense motor and speed pages into one page.~~
* Before starting main GUI, ask user to match the controllers to their respective serial ports.
* ~~Consider porting the TKinter GUI over to PyQt5, so that we have a unified GUI framework in the lab.~~
* ~~Move save/load to menubar options.~~
* ~~NIDAQ data measurement prototype.~~
* ~~NIDAQ integration into GUI.~~
* ~~NIDAQ continuous data measurement.~~
* NIDAQ change x axis into something more meaningful than Unix epoch time.
* ~~Peristaltic pump controller for move, stop, speed setting.~~
* ~~Peristaltic pump GUI widget.~~
* ~~Change the threaded controller function calls to unpack arguments.~~
* ~~Move get_zaber_unit() into the MotorControlWidget.~~
* ~~Access speeds from MotorControlWidget.~~
* ~~Move display_motor_positions into MotorWidget.~~
* ~~Convert from length to velocity by using the dicts in dicts_lists.py~~
* ~~Save set speed as a class attribute in MotorControlWidget.~~
* Safe height for motor movement.
* ~~Test array movement for spraycoater assembly.~~
* ~~TECAN syringe pumps - RS485~~
* Mass flow controllers - 40-20mA
* ~~Humidity sensors - I2C~~
* ~~Arduino control of piezoelectric nozzle.~~
* Checkpoints on the working area, e.g. slide position, handoff position, etc.

##Just for me:
List all .py files and print the number of lines of code in each:
```
git ls-files | grep "\.py$" | xargs wc -l
```

Inspiration for running multiple NI-DAQmx tasks at the same time: [link](https://stackoverflow.com/questions/59695813/ni-daqmx-python-sync-analog-inputs)

## Authors

* **Nathan Chiu** - *Initial work*
