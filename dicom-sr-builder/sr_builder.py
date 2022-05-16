import math
from datetime import datetime
from typing import Any, Tuple, List

# import grpm_uid
import numpy as np
import pydicom
from pydicom.dataset import FileMetaDataset
from pydicom.filebase import DicomBytesIO
from pydicom.uid import PYDICOM_IMPLEMENTATION_UID
from pydicom.multival import MultiValue
from pydicom.valuerep import IS
from pydicom.tag import Tag


class SRBuilder:
    """
    This allows the creation of a DICOM RTDOSE file from scratch. Lots of dummy values are added
    to the produced RTDOSE in order to fully follow the DICOM standard while allowing the user to
    save data that may not be related to a treatment. The steps for the basic usage of this class are
    simply to create a RTDoseBuilder object, add a 3D dose map with the method add_dose_grid, build the RTDose
    with the method build, and finally, save it to a file with the method save_rt_dose_to.
    """

    def __init__(self, bits_allocated: int = 16, dose_grid_scaling: float = 1.0,
                 dose_summation_type: str = "PLAN",
                 dose_type: str = "PHYSICAL",
                 dose_units: str = "GY",
                 image_orientation_patient: str = r'1\0\0\0\1\0',
                 image_position_patient: str = r'0\0\0',
                 dose_comment: str = "",
                 patient_orientation: str = "",
                 software: str = ""):
        """
        The default values selected here used to store the total physical dose (in Gy) delivered for an
        entire treatment. The right left top corner of the dose map is centered on and aligned on the
        "patient" coordinates. The other possible values are stated in the following parameters.

        :param bits_allocated: 8, 16, 32, 64, or 128 (16 is supported by most of the treatment planning systems)
        :param dose_summation_type: PLAN, MULTI_PLAN, FRACTION, BEAM, BRACHY, FRACTION_SESSION, BEAM_SESSION,
                                    BRACHY_SESSION, CONTROL_POINT or RECORD
        :param dose_type: PHYSICAL, EFFECTIVE or ERROR
        :param dose_units: GY or RELATIVE
        :param image_orientation_patient: 'x1\\y1\\z1\\x2\\y2\\z2'
        :param image_position_patient: 'x\\y\\z'
        :param dose_comment: any string
        :param patient_orientation: ['P', 'F'], ['L', 'P'] or ['L', 'F']
        :param software: any string
        """
        self.dose_summation_type = dose_summation_type
        self.dose_type = dose_type
        self.dose_units = dose_units
        self.image_orientation_patient = image_orientation_patient
        self.image_position_patient = image_position_patient
        self.dose_comment = dose_comment
        self.patient_orientation = patient_orientation
        self.software = software
        self.dose_grid_scaling = dose_grid_scaling
        self.bits_allocated = bits_allocated

        # Those attributes will be generated automatically

        self.slice_thickness = None
        self.pixel_spacing = None
        self.nbr_of_rows = None
        self.nbr_of_columns = None
        self.nbr_of_frames = None
        self.grid_frame_off_set = None
        self.pixel_data = None

        self.rt_dose = None

    def save_sr_to(self, saving_path: str) -> None:
        """
        This method simply saves the actual state of the
        pydicom object stored in the attribute self.rt_dose
        at the specified saving path. If the file already exists,
        it will be overwritten.

        :param saving_path: path to save to
        """
        if self.rt_dose is not None:
            self.rt_dose.save_as(saving_path)
        else:
            print("need log")

    def modify_rt_dose(self, attribute: str, value: Any) -> None:
        """
        This method simply changes the value associated to a DICOM tag.
        Equivalent to doing pydicom_file_dataset.attribute = value.

        :param attribute: The pydicom attribute you want to change.
        :param value: The value to set for the given attribute
        """
        if self.rt_dose is not None:
            setattr(self.rt_dose, attribute, value)
        else:
            print("need log")

    def add_dose_grid(self, dose_grid: np.ndarray, voxel_size: Tuple or List, axis_z_y_x: bool = True,
                      convert_to_int: bool = False) -> None:
        """
        This method allow the user to specify the 3D dose grid before building the RTDOSE. If the argument
        axis_z_y_x is set to false, this method will simply swap the axes in order to have a matrix of (z, y, x).
        If the dose_grid is not already in intX where X is the bits-allocated given in the construction of the
        RTDoseBuilder object, set the convert_to_int argument to True. This method will then convert the dose grid
        to the right type and update the scaling_factor to include the factor coming from the conversion.

        :param convert_to_int: Whether or not this method should convert the dose map to the right type
        :param axis_z_y_x: Is the input in the (z, y, x) format?
        :param dose_grid: The actual dose grid
        :param voxel_size: voxel size in mm (x, y, z) or [x, y, z] format
        :return:
        """
        if axis_z_y_x is False:
            dose_grid = np.swapaxes(dose_grid, 0, 2)

        value_type = np.uint16
        if self.bits_allocated == 8:
            value_type = np.uint8
        elif self.bits_allocated == 16:
            value_type = np.uint16
        elif self.bits_allocated == 32:
            value_type = np.uint32
        elif self.bits_allocated == 64:
            value_type = np.uint64
        elif self.bits_allocated == 128:
            value_type = np.uint8

        if convert_to_int:
            conversion_factor = 10 ** (math.floor(np.log10(np.ma.masked_where(dose_grid == 0.0, dose_grid).min())))
            if conversion_factor >= 1.0:
                conversion_factor = 1.0
            self.dose_grid_scaling = self.dose_grid_scaling * conversion_factor
            dose_grid = (dose_grid / conversion_factor).astype(dtype=value_type)
        else:
            if dose_grid.dtype != value_type:
                print("log warning")
                dose_grid = dose_grid.astype(dtype=value_type)

        dimensions = dose_grid.shape
        self.pixel_data = dose_grid
        self.slice_thickness = voxel_size[2]
        self.pixel_spacing = f'{voxel_size[1]}\\{voxel_size[0]}'
        self.nbr_of_rows = dimensions[1]
        self.nbr_of_columns = dimensions[2]
        self.nbr_of_frames = dimensions[0]
        self._generate_offset_vector(dimensions[0])

    def _generate_offset_vector(self, nbr_of_frames: int):
        """
        This method simply generates the offset vector, which is in most cases a
        vector of [1, 2, 3, 4, ..., nbr_of_frame]
        :param nbr_of_frames:
        :return:
        """
        offset_vector = np.arange(0, nbr_of_frames)
        self.grid_frame_off_set = MultiValue(IS, offset_vector)

    def build(self) -> None:
        """
        This method builds the actual RTDOSE. In here, all the information
        related to the DICOM file format is set before actually adding the content
        of the DICOM using _apply_metadata_to_rtdose().
        """
        if self.pixel_data is not None:
            # Inspired by https://pydicom.github.io/pydicom/stable/auto_examples/input_output/plot_write_dicom.html
            rtdose_class_uid = '1.2.840.10008.5.1.4.1.1.481.2'
            # Radiation therapy dose storage class
            instance_uid = str(grpm_uid.generate_uid())

            self.rt_dose = pydicom.FileDataset(None, {}, file_meta=None, preamble=b"\0" * 128)

            # Set the transfer syntax
            self.rt_dose.is_little_endian = True
            self.rt_dose.is_implicit_VR = True

            self.rt_dose.SOPClassUID = rtdose_class_uid
            self.rt_dose.SOPInstanceUID = instance_uid

            self._apply_metadata_to_rtdose()

            # Apply file meta
            file_meta = FileMetaDataset()
            file_meta.FileMetaInformationVersion = b'\x00\x01'
            file_meta.MediaStorageSOPClassUID = rtdose_class_uid
            file_meta.MediaStorageSOPInstanceUID = instance_uid
            file_meta.ImplementationClassUID = PYDICOM_IMPLEMENTATION_UID
            file_meta.TransferSyntaxUID = '1.2.840.10008.1.2'

            file_meta.is_little_endian = True
            file_meta.is_implicit_VR = False

            pydicom.dataset.validate_file_meta(file_meta, enforce_standard=True)

            # file_meta.FileMetaInformationGroupLength = 0
            # Write the File Meta Information Group elements
            # first write into a buffer to avoid seeking back, that can be
            # expansive and is not allowed if writing into a zip file
            buffer = DicomBytesIO()
            buffer.is_little_endian = True
            buffer.is_implicit_VR = False
            pydicom.filewriter.write_dataset(buffer, file_meta)

            # CODE FROM THE PYDICOM LIB:
            # If FileMetaInformationGroupLength is present it will be the first written
            #   element and we must update its value to the correct length.
            # Update the FileMetaInformationGroupLength value, which is the number
            #   of bytes from the end of the FileMetaInformationGroupLength element
            #   to the end of all the File Meta Information elements.
            # FileMetaInformationGroupLength has a VR of 'UL' and so has a value
            #   that is 4 bytes fixed. The total length of when encoded as
            #   Explicit VR must therefore be 12 bytes.
            file_meta.FileMetaInformationGroupLength = buffer.tell() - 12
            del buffer

            self.rt_dose.file_meta = file_meta

    def _apply_metadata_to_rtdose(self) -> None:
        """
        This method adds all the content to the DICOM. Here is a list of all the tags that
        were filled with default value:

        PatientID = "Dose%date%_%time" +
        PatientName = "Unknown^Unknown"
        PatientBirthDate = current_date
        PatientSex = "O"
        StudyDate = current_date
        StudyTime = current_time
        ReferringPhysicianName = "Unknown^Unknown"
        StudyID = ""
        StudyDescription = ''
        InstitutionName = ""

        SeriesDescription = ""
        SeriesDate = current_date
        SeriesTime = current_time
        OperatorsName = "Unknown^Unknown"
        SeriesNumber = 1

        InstanceCreationDate = current_date
        InstanceCreationTime = current_time

        Manufacturer = '"
        InstanceNumber = 1
        ContentDate = current_date
        ContentTime = current_time
        PhotometricInterpretation = 'MONOCHROME2'

        See https://dicom.innolitics.com/ciods/rt-dose/
        """
        current_date = datetime.now()

        # Patient Layer

        self.rt_dose.PatientID = "Dose" + current_date.strftime('%Y%m%d') + "_" + current_date.strftime('%H%M%S.%f')
        self.rt_dose.PatientName = "Unknown^Unknown"
        self.rt_dose.PatientBirthDate = current_date.strftime('%Y%m%d')
        self.rt_dose.PatientSex = "O"

        # Study layer

        self.rt_dose.StudyDate = current_date.strftime('%Y%m%d')
        self.rt_dose.StudyTime = current_date.strftime('%H%M%S.%f')
        self.rt_dose.AccessionNumber = ""
        self.rt_dose.ReferringPhysicianName = "Unknown^Unknown"
        self.rt_dose.StudyInstanceUID = grpm_uid.generate_uid()
        self.rt_dose.StudyID = ""
        self.rt_dose.StudyDescription = ''
        self.rt_dose.InstitutionName = ""

        # Series Layer

        self.rt_dose.SeriesDescription = ""
        self.rt_dose.SeriesDate = current_date.strftime('%Y%m%d')
        self.rt_dose.SeriesTime = current_date.strftime('%H%M%S.%f')  # long format with micro seconds
        self.rt_dose.Modality = 'RTDOSE'
        self.rt_dose.OperatorsName = "Unknown^Unknown"
        self.rt_dose.SeriesInstanceUID = grpm_uid.generate_uid()
        self.rt_dose.SeriesNumber = 1

        # Frame of Reference module

        self.rt_dose.FrameOfReferenceUID = str(grpm_uid.generate_uid())
        self.rt_dose.PositionReferenceIndicator = ''

        # Instance Layer

        self.rt_dose.InstanceCreationDate = current_date.strftime('%Y%m%d')
        self.rt_dose.InstanceCreationTime = current_date.strftime('%H%M%S.%f')  # long format with micro seconds

        # General Equipement module

        self.rt_dose.Manufacturer = ''
        self.rt_dose.SoftwareVersions = self.software

        # General Image module

        self.rt_dose.InstanceNumber = 1
        self.rt_dose.PatientOrientation = self.patient_orientation
        self.rt_dose.FrameIncrementPointer = Tag(0x3004, 0x000c)
        self.rt_dose.ContentDate = current_date.strftime('%Y%m%d')
        self.rt_dose.ContentTime = current_date.strftime('%H%M%S.%f')  # long format with micro seconds

        # Image Plane module

        self.rt_dose.SliceThickness = self.slice_thickness
        self.rt_dose.ImagePositionPatient = self.image_position_patient
        self.rt_dose.ImageOrientationPatient = self.image_orientation_patient
        self.rt_dose.PixelSpacing = self.pixel_spacing

        # Image Pixel module

        self.rt_dose.SamplesPerPixel = 1
        self.rt_dose.PhotometricInterpretation = 'MONOCHROME2'
        self.rt_dose.Rows = self.nbr_of_rows
        self.rt_dose.Columns = self.nbr_of_columns
        self.rt_dose.NumberOfFrames = self.nbr_of_frames
        self.rt_dose.BitsAllocated = self.bits_allocated
        self.rt_dose.BitsStored = self.rt_dose.BitsAllocated  # For RT Doses, Bits Stored (0028,0101) shall be
        # equal to Bits Allocated (0028,0100).
        self.rt_dose.HighBit = self.rt_dose.BitsStored - 1  # For RT Doses, High Bit (0028,0102) shall be one
        # less than the value of Bits Stored (0028,0101).
        self.rt_dose.PixelRepresentation = 0  # 0000H
        self.rt_dose.PixelData = self.pixel_data.tobytes()

        # RT DOSE module

        self.rt_dose.DoseUnits = self.dose_units
        self.rt_dose.DoseType = self.dose_type
        self.rt_dose.DoseSummationType = self.dose_summation_type
        self.rt_dose.GridFrameOffsetVector = self.grid_frame_off_set
        # provided if a dose distribution is encoded as a multi-frame image
        self.rt_dose.DoseGridScaling = str(self.dose_grid_scaling)
        self.rt_dose.DoseComment = self.dose_comment
