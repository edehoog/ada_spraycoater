# Spraycoater

Repository for the AdaMEA spraycoater, codename Aquaman.
<!--
Initial vision is to have the nozzle mounted onto a 2-link telescoping Z stage, all of which is mounted to an XY stage from above.
The nozzle will be able to position itself (*within an enclosure?*) above a substrate, and deposit material on the substrate.
 -->
## Check your equipment:
* Motion setup:

| Stage Part # | Max Travel | Max Speed | Steps per rev. | Distance per rev. | Link |
|--------------|------------|-----------|----------------|-------------------|------|
|X-LRQ450DP-E01C|450mm|840mm/s|200|25.4mm|[link](https://www.zaber.com/products/linear-stages/X-LRQ-EC/details/X-LRQ450DP-E01C)|
|X-LRQ600DP-E01C|600mm|840mm/s|200|25.4mm|[link](https://www.zaber.com/products/linear-stages/X-LRQ-EC/details/X-LRQ600DP-E01C)|
|X-LRQ075DP-E01C|75mm |840mm/s|200|25.4mm|[link](https://www.zaber.com/products/linear-stages/X-LRQ-EC/details/X-LRQ075DP-E01C)|
|LSM100B-E03T4|101.6mm|104mm/s|200|2.4384mm| [link](https://www.zaber.com/products/linear-stages/LSM-E/noAD/details/LSM100B-E03T4)|
|X-MCB2 (X-series controller)| n/a | n/a | n/a | n/a | [link](https://www.zaber.com/products/controllers-joysticks/X-MCB2/details/X-MCB2)|

Refer to [here](https://www.zaber.com/id-mapping?fw=7.12) for peripheral IDs that should be set during first-time setup.

* Nozzle setup:
    * Piezoelectric nozzle
    * Ultrasonic broadband piezo signal generator
    * Stainless steel needle
    * Pneumatic needle actuator
* Hot plate setup:
    * Corning 420D, PID controlled using an Arduino.
* Arduino setup:
    * Arduino MEGA 2560.
    * Using low-pass filter to convert PWM pins into true analog pins.
    * Communicates with Python program through serial communication.
* TECAN syringe pump setup:
    * Using a Tecan Cavro Centris with a 2.5mL syringe.
* Ultrasonic bath
* Waste beaker
* Vial tray for sample reception from Zippleback.

<!-- Markdown test for anchors: [click here](#deployment) -->
## Getting Started

This section provides details on how to install prerequisites for running the spraycoater software.
At the end of this section you should be able to run the spraycoater locally.
<!-- Work-in-progress. This section should provide details on how to set up each part of the system. -->
See [the deployment section](#deployment) for notes on how to deploy the spraycoater as a server.

### Prerequisites


#### Required Python packages

**Windows, PyCharm**:
PyCharm can be downloaded from [here](https://www.jetbrains.com/pycharm/download/#section=windows).
Make sure to set up PyCharm with `Python 3.8`
If you would like to set up a virtual environment, now is the time to do so,

Open `requirements.txt` in PyCharm.
At some point, PyCharm will ask to install all packages found in `requirements.txt`.
Accept, and move on to the next step.

**On Ubuntu:**

Python comes pre-installed on Ubuntu. If you're looking for an IDE and aren't already a vim-head, I recommend [Atom](https://atom.io/).
Navigate to the project directory and do:
```
pip install -r requirements.txt
```

#### Installing Arduino IDE
**Platform Independent:**
Visit [the Arduino software page](https://www.arduino.cc/en/Main/Software), download the IDE, and install it.

**Ubuntu users:** don't install the one from PPAs, the official page has the most up to date software.

<!-- #### Installing pip3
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
Add in an example for how to get the stages to move, as a check that everything was done correctly. -->

#### Install NI-DAQmx
**On Windows:**

Click [here](https://www.ni.com/en-ca/support/downloads/drivers/download.ni-daqmx.html) to visit National Instrument's NI-DAQmx download page and install NI-DAQmx and the associated toolchain.
Then, navigate as in the [Pyserial installation step](#install-pyserial-for-serial-communications) and search for `nidaqmx`.
The Python package relies on the Windows libraries the Windows installation.

**On Ubuntu:**

People have had varying success with NI-DAQmx on anything more recent than Ubuntu 10.04, so much so that it can be considered unsupported for Linux systems.
Until NI decides to support it, you can aim your complaints at their [official support page](https://www.ni.com/en-ca/support.html).

## Running the GUI:
The spraycoater software has a primitive GUI associated with it.
The GUI provides options for controlling the motors, Arduino, and individual components of the spraycoater.
Extending the GUI to provide more advanced actions is a work-in-progress.
You can run the GUI by running `main.py`.

## Running a test spray

### The tests:

In the `scripts` directory, you will find many `test_ABC.py` scripts.
These scripts can be used to quickly initialize and perform a spraycoater sequence.
To use these scripts, edit `dullahan.py` to import the test you want to use (e.g. `import test_ABC as test_to_run`) and run `dullahan.py`.


## Deployment

To deploy the spraycoater in a production run in tandem with Zippleback, visit [the `spraycoater_server` repository](https://gitlab.com/ada-chem/ada_tools/-/tree/master/packages/spraycoater)

<!-- ## Ideas list:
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
* Checkpoints on the working area, e.g. slide position, handoff position, etc. -->

<!-- ##Just for me:
List all .py files and print the number of lines of code in each:
```
git ls-files | grep "\.py$" | xargs wc -l
``` -->

<!-- Inspiration for running multiple NI-DAQmx tasks at the same time: [link](https://stackoverflow.com/questions/59695813/ni-daqmx-python-sync-analog-inputs) -->

## Authors

* **Nathan Chiu**
