from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="utg932e-controller",
    version="1.0.0",
    author="José",
    description="UTG932E Wave Generator Controller for Raspberry Pi and Windows",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/JOSE5673/utg932e-controller",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Education",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Interface Engine/Protocol Translators",
        "Topic :: System :: Hardware :: Hardware Drivers",
    ],
    python_requires=">=3.8",
    install_requires=[
        "pyvisa>=1.14.1",
        "pyvisa-py>=0.7.1",
        "pyserial>=3.5",
        "pyusb>=1.2.1",
        "psutil>=5.9.0",
    ],
    extras_require={
        "raspberry-pi": ["smbus2>=0.4.2", "RPi.GPIO>=0.7.1"],
        "windows": ["tkinter"],
    },
)
