from setuptools import setup, find_packages
import sys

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
    'cycler',
    'ftd2xx',
    'ftdi-serial',
    'future',
    'matplotlib',
    'nidaqmx',
    'north-devices',
    'north-utils',
    'numpy',
    'obs-websocket-py',
    'protobuf',
    'pygame',
    'pyparsing',
    # 'pypiwin32; platform_system == "Windows',
    'PyQt5',
    'PyQt5-sip',
    'pyqtgraph',
    'pyserial',
    'python-dateutil',
    # 'pywin32',
    'Rx',
    'scipy',
    'simple-pid',
    'six',
    'typing-extensions',
    'zaber-motion',
    'zaber-motion-bindings-windows',
    "ada_tools.obs_video @ git+https://gitlab.com/ada-chem/ada_tools.git@master#egg=ada_tools.obs_video&subdirectory=packages/obs_video"] \
    + \
    ['pypiwin32', 'pywin32'] if sys.platform.startswith("win") else []

EXTRA_REQUIRES = {
}

package_list = [
                "arduino_controller",
                "cavro_controller",
                # "central_controller",
                # "hot_plate_controller",
                "motor_controller",
                "nidaq_controller",
                # "obs_controller",
                # "peristaltic_controller",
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
