from setuptools import setup, find_packages

setup(
    name="dicom_sr_builder",
    version="0.0.1",
    author="Samuel Ouellet",
    author_email="samuel.ouellet.10@ulaval.ca",
    description="Tool to easily store various information into a dicom SR",
    url="https://gitlab.chudequebec.ca/sam23/dicom-sr-builder.git",
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
    packages=find_packages(),
    install_requires=["grpm-uid"],
    python_requires=">=3.8",
)
