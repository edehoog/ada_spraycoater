from setuptools import setup, find_packages

PACKAGE = 'spraycoater'
# NAME = f'ada_tools.{PACKAGE}'
# NAME = f'ada_tools.{PACKAGE}'
NAME = 'src.spraycoater'

# about = {}
# with open(f'{PACKAGE}/__about__.py') as fp:
#     exec(fp.read(), about)

with open("README.md", "r") as fh:
    DESCRIPTION = fh.read()

INSTALL_REQUIRES = [
    cycler == 0.10.0
    ftd2xx == 1.1.2
    ftdi - serial == 0.1.9
    future == 0.18.2
    matplotlib == 3.3.3
    nidaqmx == 0.5.7
    north - devices == 0.3.5
    north - utils == 0.0.13
    numpy == 1.19.4
    protobuf == 3.13.0
    pygame == 2.0.0
    pyparsing == 2.4.7
    pypiwin32 == 223
    PyQt5 == 5.15.2
    PyQt5 - sip == 12.8.1
    pyqtgraph == 0.11.0
    pyserial == 3.5
    python - dateutil == 2.8.1
    pywin32 == 300
    Rx == 3.1.1
    scipy == 1.5.4
    six == 1.15.0
    typing-extensions == 3.7.4.3
    zaber-motion == 2.0.1
    zaber-motion-bindings-windows == 2.0.1

]

EXTRA_REQUIRES = {
}

package_list = [
                "arduino_controller",
                "cavro_controller",
                "central_controller",
                "hot_plate_controller",
                "motor_controller",
                "nidaq_controller",
                "peristaltic_controller",
                "spraycoater_controller",
                "tools",
                ]

packages = [PACKAGE]
for package in package_list:
    packages.append(f'{PACKAGE}.{package}')

setup(
    name=NAME,
    # version=about["__version__"],
    install_requires=INSTALL_REQUIRES,
    extra_requires=EXTRA_REQUIRES,
    packages=packages,
    package_dir={'':'src'},
    package_data={},
    zip_safe=False,
)