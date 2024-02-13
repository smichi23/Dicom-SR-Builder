# Copyright (C) 2023 Samuel Ouellet and Luc Beaulieu

# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.

# You should have received a copy of the GNU Affero General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.

from datetime import datetime
import logging

import grpm_uid
import pydicom
from pydicom.dataset import FileMetaDataset
from pydicom.filebase import DicomBytesIO
from pydicom.uid import PYDICOM_IMPLEMENTATION_UID
from dicom_sr_builder.sr_tags import ContentSequence, SR_TYPING, ReferencedInstanceSequence, ConceptNameCodeSequence

_logger = logging.getLogger(__name__)


class SRBuilder:
    """
    This allows the creation of a DICOM RTDOSE file from scratch. Lots of dummy values are added
    to the produced RTDOSE in order to fully follow the DICOM standard while allowing the user to
    save data that may not be related to a treatment. The steps for the basic usage of this class are
    simply to create a RTDoseBuilder object, add a 3D dose map with the method add_dose_grid, build the RTDose
    with the method build, and finally, save it to a file with the method save_rt_dose_to.
    """

    def __init__(self, sr_target_file_path=None, purpose_of_reference_code: dict = None):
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

        self.sr_target_file_path = sr_target_file_path
        if self.sr_target_file_path is not None:
            assert purpose_of_reference_code is not None
        self.purpose_of_reference_code = purpose_of_reference_code
        self.dicom_sr = None
        self.content_sequence = None

    def save_sr_to(self, saving_path: str) -> None:
        """
        This method simply saves the actual state of the
        pydicom object stored in the attribute self.dicom_sr
        at the specified saving path. If the file already exists,
        it will be overwritten.

        :param saving_path: path to save to
        """
        if self.dicom_sr is not None:
            self.dicom_sr.save_as(saving_path)
        else:
            _logger.warning("need log")

    def add_content_sequence(self, content_sequence) -> None:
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
        if self.is_content_sequence_valid(content_sequence):
            self.content_sequence = content_sequence

    @staticmethod
    def is_code_sequence_valid(concept_name_code_sequence):
        try:
            if type(concept_name_code_sequence) != dict:
                _logger.warning(f"{concept_name_code_sequence} should be a dict with the following keys: CodeValue,"
                             f"CodeMeaning and CodingSchemeDesignator")
                raise ValueError
            if type(concept_name_code_sequence["CodeValue"]) != str:
                _logger.warning(f"{concept_name_code_sequence} CodeValue should be a int in str")
                raise ValueError
            if type(concept_name_code_sequence["CodeMeaning"]) is not str:
                _logger.warning(f"{concept_name_code_sequence} CodeMeaning should be a string")
                raise ValueError

            if type(concept_name_code_sequence["CodingSchemeDesignator"]) is not str:
                _logger.warning(f"{concept_name_code_sequence} CodingSchemeDesignator should be a string")

                raise ValueError

            return True
        except (ValueError, KeyError, TypeError):
            return False

    @classmethod
    def is_content_sequence_valid(cls, content_sequence, first_level=True):
        try:
            if first_level:
                if content_sequence["ValueType"] != "CONTAINER":
                    _logger.warning("First level ValueType should be CONTAINER")
                    raise ValueError
                if content_sequence["ContinuityOfContent"] not in ["SEPERATE", "CONTINUOUS"]:
                    _logger.warning("First level ContinuityOfContent should be SEPERATE or CONTINUOUS")
                    raise ValueError
                if type(content_sequence["Value"]) is not list:
                    _logger.warning(f"{content_sequence} Value should be a CONTAINER (list)")
                    raise ValueError
                if "RelationshipType" in content_sequence.keys():
                    _logger.warning(f"First level should not have a RelationshipType")
                    raise ValueError

                for container in content_sequence["Value"]:
                    if not cls.is_content_sequence_valid(container, False):
                        return False

            else:
                if type(content_sequence["RelationshipType"]) is not str:
                    _logger.warning(f"{content_sequence} RelationshipType should be a string")
                    raise ValueError

                if content_sequence["ValueType"] not in SR_TYPING:
                    _logger.warning(f"{content_sequence} CodeValue should be in {SR_TYPING}")
                    raise ValueError

                value_type = content_sequence["ValueType"]
                if value_type == "TEXT":
                    if type(content_sequence["Value"]) is not str:
                        _logger.warning(f"{content_sequence} Value should be a string")
                        raise ValueError

                elif value_type == "CONTAINER":
                    if content_sequence["ContinuityOfContent"] not in ["SEPERATE", "CONTINUOUS"]:
                        _logger.warning(f"{content_sequence} ContinuityOfContent should be SEPERATE or CONTINUOUS")
                        raise ValueError

                    if type(content_sequence["Value"]) is not list:
                        _logger.warning(f"{content_sequence} Value should be a CONTAINER (list)")
                        raise ValueError

                    for container in content_sequence["Value"]:
                        if not cls.is_content_sequence_valid(container, False):
                            return False

                elif value_type == "CODE":
                    if not cls.is_code_sequence_valid(content_sequence["ConceptCodeSequence"]):
                        return False

                    if "Value" in content_sequence.keys():
                        if type(content_sequence["Value"]) != list:
                            _logger.warning(f"{content_sequence} Value should be a CONTAINER or a Code (list)")
                            raise ValueError

                        for container in content_sequence["Value"]:
                            if not cls.is_content_sequence_valid(container, False):
                                return False

                elif value_type == "NUM":
                    pass
                elif value_type == "PNAME":
                    pass
                elif value_type == "DATE":
                    pass
                elif value_type == "DATETIME":
                    pass
                elif value_type == "UIDREF":
                    pass
                elif value_type == "IMAGE":
                    pass
                elif value_type == "COMPOSITE":
                    pass
                elif value_type == "SCOORD":
                    pass
                elif value_type == "TCOORD":
                    pass

            if not cls.is_code_sequence_valid(content_sequence["ConceptNameCodeSequence"]):
                return False

            return True

        except (KeyError, ValueError):
            return False

    def build(self) -> None:
        """
        This method builds the actual RTDOSE. In here, all the information
        related to the DICOM file format is set before actually adding the content
        of the DICOM using _apply_metadata_to_rtdose().
        """
        if self.content_sequence is not None:
            # Inspired by https://pydicom.github.io/pydicom/stable/auto_examples/input_output/plot_write_dicom.html
            basic_text_sr_class_uid = '1.2.840.10008.5.1.4.1.1.88.11'
            # Radiation therapy dose storage class
            instance_uid = str(grpm_uid.generate_uid())

            self.dicom_sr = pydicom.FileDataset(None, {}, file_meta=None, preamble=b"\0" * 128)

            # Set the transfer syntax
            self.dicom_sr.is_little_endian = True
            self.dicom_sr.is_implicit_VR = True

            self.dicom_sr.SOPClassUID = basic_text_sr_class_uid
            self.dicom_sr.SOPInstanceUID = instance_uid

            self._apply_metadata_to_sr()

            # Apply file meta
            file_meta = FileMetaDataset()
            file_meta.FileMetaInformationVersion = b'\x00\x01'
            file_meta.MediaStorageSOPClassUID = basic_text_sr_class_uid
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

            self.dicom_sr.file_meta = file_meta

    def _adapt_sr_to_existing_study(self, path_to_file):
        if self.dicom_sr is not None:
            file = pydicom.dcmread(path_to_file)

            # Patient Layer

            self.dicom_sr.PatientID = file.PatientID
            self.dicom_sr.PatientName = file.PatientName
            self.dicom_sr.PatientBirthDate = file.PatientBirthDate
            self.dicom_sr.PatientSex = file.PatientSex

            # Study layer

            self.dicom_sr.StudyDate = file.StudyDate
            self.dicom_sr.StudyTime = file.StudyTime
            self.dicom_sr.AccessionNumber = file.AccessionNumber
            try:
                self.dicom_sr.SeriesDescription = file.SeriesDescription
            except AttributeError:
                pass
            try:
                self.dicom_sr.InstitutionName = file.InstitutionName
            except AttributeError:
                pass
            try:
                self.dicom_sr.InstitutionalDepartmentalName = file.InstitutionalDepartmentalName
            except AttributeError:
                pass
            self.dicom_sr.ReferringPhysicianName = file.ReferringPhysicianName
            self.dicom_sr.StudyInstanceUID = file.StudyInstanceUID
            self.dicom_sr.StudyID = file.StudyID
            try:
                self.dicom_sr.StudyDescription = file.StudyDescription
            except AttributeError:
                pass

    def _apply_metadata_to_sr(self) -> None:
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

        self.dicom_sr.PatientID = "SR" + current_date.strftime('%Y%m%d') + "_" + current_date.strftime('%H%M%S.%f')
        self.dicom_sr.PatientName = "Unknown^Unknown"
        self.dicom_sr.PatientBirthDate = current_date.strftime('%Y%m%d')
        self.dicom_sr.PatientSex = "O"

        # Study layer

        self.dicom_sr.StudyDate = current_date.strftime('%Y%m%d')
        self.dicom_sr.StudyTime = current_date.strftime('%H%M%S.%f')
        self.dicom_sr.AccessionNumber = ""
        self.dicom_sr.ReferringPhysicianName = "Unknown^Unknown"
        self.dicom_sr.StudyInstanceUID = grpm_uid.generate_uid()
        self.dicom_sr.StudyID = ""
        self.dicom_sr.StudyDescription = ''
        self.dicom_sr.InstitutionName = ""

        # Series Layer

        self.dicom_sr.SeriesDescription = ""
        self.dicom_sr.SeriesDate = current_date.strftime('%Y%m%d')
        self.dicom_sr.SeriesTime = current_date.strftime('%H%M%S.%f')  # long format with micro seconds
        self.dicom_sr.Modality = 'SR'
        self.dicom_sr.SeriesInstanceUID = grpm_uid.generate_uid()
        self.dicom_sr.SeriesNumber = 1

        # Instance Layer

        self.dicom_sr.ContentDate = current_date.strftime('%Y%m%d')
        self.dicom_sr.ContentTime = current_date.strftime('%H%M%S.%f')
        self.dicom_sr.InstanceNumber = 1
        self.dicom_sr.InstanceCreationDate = current_date.strftime('%Y%m%d')
        self.dicom_sr.InstanceCreationTime = current_date.strftime('%H%M%S.%f')  # long format with micro seconds
        if self.sr_target_file_path is not None:
            ref_dicom = pydicom.dcmread(self.sr_target_file_path)
            self.dicom_sr.add(ReferencedInstanceSequence(ref_dicom.SOPClassUID, ref_dicom.SOPInstanceUID,
                                                         self.purpose_of_reference_code["CodeValue"],
                                                         self.purpose_of_reference_code["CodeMeaning"],
                                                         self.purpose_of_reference_code["CodingSchemeDesignator"]))
            self._adapt_sr_to_existing_study(self.sr_target_file_path)

        # TODO: Add Referenced Request Sequence
        # TODO: Add Perormed ProcedureCode Sequence

        self.dicom_sr.CompletionFlag = "COMPLETE"
        self.dicom_sr.VerificationFlag = "UNVERIFIED"
        self.dicom_sr.ValueType = self.content_sequence["ValueType"]
        self.dicom_sr.ContinuityOfContent = self.content_sequence["ContinuityOfContent"]
        self.dicom_sr.add(ConceptNameCodeSequence(self.content_sequence["ConceptNameCodeSequence"]["CodeValue"],
                                                  self.content_sequence["ConceptNameCodeSequence"]["CodeMeaning"],
                                                  self.content_sequence["ConceptNameCodeSequence"][
                                                      "CodingSchemeDesignator"]))
        for content in self.content_sequence["Value"]:
            try:
                self.dicom_sr.ContentSequence += [ContentSequence(content)]

            except AttributeError:
                self.dicom_sr.add(pydicom.DataElement((0x0040, 0xa730), "SQ", [ContentSequence(content)]))
