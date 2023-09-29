from setuptools import setup, find_packages

setup(
    name="dicom_sr_builder",
    version="0.0.1",
    author="Samuel Ouellet",
    author_email="samuel.ouellet.10@ulaval.ca",
    description="Tool to easily store various information into a dicom SR",
    url="https://gitlab.chudequebec.ca/sam23/dicom-sr-builder.git",
    classifiers=[
        "Programming Language :: Python :: 3.8",
        "License :: OSI Approved :: GNU Affero General Public License v3.0",
        "Operating System :: OS Independent",
    ],
    license_files = ('LICENSE.txt',),
    install_requires=['grpm-uid @ git+https://gitlab.chudequebec.ca/sam23/grpm_uid.git',
                      'pytest==7.1.2'],
    packages=find_packages(),
    python_requires=">=3.8",
)
