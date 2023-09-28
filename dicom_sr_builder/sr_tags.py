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

import pydicom

SR_TYPING = [
    "CONTAINER",
    "TEXT",
    "CODE",
    "NUM",
    "PNAME",
    "DATE",
    "TIME",
    "DATETIME",
    "UIDREF",
    "IMAGE",
    "WAVEFORM",
    "COMPOSITE",
    "SCOORD",
    "TCOORD"]


def ValueType(value_type: str):
    assert value_type in SR_TYPING
    return pydicom.DataElement((0x0040, 0xa040), "CS", value_type)


def TextValue(text_value: str):
    return pydicom.DataElement((0x0040, 0xa160), "UT", text_value)


def PersonName(person_name: str):
    return pydicom.DataElement((0x0040, 0xa123), "PN", person_name)


def Date(date: str):
    return pydicom.DataElement((0x0040, 0xa121), "DA", date)


def DateTime(date_time: str):
    return pydicom.DataElement((0x0040, 0xa120), "DT", date_time)


def UIDRef(uid: str):
    return pydicom.DataElement((0x0040, 0xa124), "UI", uid)


def ContinuityOfContent(contunuity_of_content):
    return pydicom.DataElement((0x0040, 0xa050), "CS", contunuity_of_content)


def NumericValue(num_value: float):
    return pydicom.DataElement((0x0040, 0xa30a), "DS", num_value)


def CodeValue(code_value: str):
    return pydicom.DataElement((0x0008, 0x0100), "SH", code_value)


def CodeMeaning(code_meaning):
    return pydicom.DataElement((0x0008, 0x0104), "LO", code_meaning)


def CodingSchemeDesignator(code_scheme_designator):
    return pydicom.DataElement((0x0008, 0x0102), "SH", code_scheme_designator)


def ConceptCodeSequence(code_value, code_meaning, coding_scheme_designator):
    dataset = pydicom.Dataset()
    dataset.add(CodeValue(code_value))
    dataset.add(CodeMeaning(code_meaning))
    dataset.add(CodingSchemeDesignator(coding_scheme_designator))

    return pydicom.DataElement((0x0040, 0xa168), "SQ", [dataset])


def ConceptNameCodeSequence(code_value, code_meaning, coding_scheme_designator):
    dataset = pydicom.Dataset()
    dataset.add(CodeValue(code_value))
    dataset.add(CodeMeaning(code_meaning))
    dataset.add(CodingSchemeDesignator(coding_scheme_designator))

    return pydicom.DataElement((0x0040, 0xa043), "SQ", [dataset])


def RelationshipType(relationship_type):
    return pydicom.DataElement((0x0040, 0xa010), "CS", relationship_type)


def ContentSequence(content_sequence_dict):
    dataset = pydicom.Dataset()
    dataset.add(RelationshipType(content_sequence_dict["RelationshipType"]))
    dataset.add(ConceptNameCodeSequence(content_sequence_dict["ConceptNameCodeSequence"]["CodeValue"],
                                        content_sequence_dict["ConceptNameCodeSequence"]["CodeMeaning"],
                                        content_sequence_dict["ConceptNameCodeSequence"]["CodingSchemeDesignator"]))
    dataset.add(ValueType(content_sequence_dict["ValueType"]))
    value_type = content_sequence_dict["ValueType"]

    if "Value" not in content_sequence_dict.keys() and value_type == "CODE":
        value = None
    else:
        value = content_sequence_dict["Value"]

    if value_type == "TEXT":
        dataset.add(TextValue(value))
    elif value_type == "CODE":
        dataset.add(ConceptCodeSequence(content_sequence_dict["ConceptCodeSequence"]["CodeValue"],
                                        content_sequence_dict["ConceptCodeSequence"]["CodeMeaning"],
                                        content_sequence_dict["ConceptCodeSequence"]["CodingSchemeDesignator"]))
        if "Value" in content_sequence_dict.keys():
            for content_sequence in content_sequence_dict["Value"]:
                try:
                    dataset.ReferencedDoseSequence += [ContentSequence(content_sequence)]

                except AttributeError:
                    dataset.add(pydicom.DataElement((0x0040, 0xa730), "SQ", [ContentSequence(content_sequence)]))

    elif value_type == "NUM":
        if "MeasurementUnitsCodeSequence" in content_sequence_dict.keys():
            dataset.add(MeasuredValueSequence(value, content_sequence_dict["MeasurementUnitsCodeSequence"]["CodeMeaning"],
                                              content_sequence_dict["MeasurementUnitsCodeSequence"]["CodingSchemeDesignator"]
                                              ))
        else:
            dataset.add(NumericValue(value))
    elif value_type == "PNAME":
        dataset.add(PersonName(value))
    elif value_type == "DATE":
        dataset.add(Date(value))
    elif value_type == "DATETIME":
        dataset.add(DateTime(value))
    elif value_type == "UIDREF":
        dataset.add(UIDRef(value))
    elif value_type == "IMAGE":
        dataset.add(ReferencedInstanceSequence(value["ReferencedSOPClassUID"],
                                               value["ReferencedSOPInstanceUID"],
                                               value["PurposeOfReferenceCodeSequence"]["CodeValue"],
                                               value["PurposeOfReferenceCodeSequence"]["CodeMeaning"],
                                               value["PurposeOfReferenceCodeSequence"]["CodeSchemeDesignator"],
                                               ))
    elif value_type == "COMPOSITE":
        pass
    elif value_type == "SCOORD":
        pass
    elif value_type == "TCOORD":
        pass
    elif value_type == "CONTAINER":
        dataset.add(ContinuityOfContent(content_sequence_dict["ContinuityOfContent"]))
        for content_sequence in content_sequence_dict["Value"]:
            try:
                dataset.ContentSequence += [ContentSequence(content_sequence)]

            except AttributeError:
                dataset.add(pydicom.DataElement((0x0040, 0xa730), "SQ", [ContentSequence(content_sequence)]))

    return dataset


def PurposeOfReferenceCodeSequence(code_value, code_meaning, coding_scheme_designator):
    dataset = pydicom.Dataset()
    dataset.add(CodeValue(code_value))
    dataset.add(CodeMeaning(code_meaning))
    dataset.add(CodingSchemeDesignator(coding_scheme_designator))

    return pydicom.DataElement((0x0040, 0xa170), "SQ", [dataset])


def ReferencedSOPClassUID(referenced_sop_class_uid):
    return pydicom.DataElement((0x0008, 0x1150), "UI", referenced_sop_class_uid)


def ReferencedSOPInstanceUID(referenced_sop_Instance_uid):
    return pydicom.DataElement((0x0008, 0x1155), "UI", referenced_sop_Instance_uid)


def ReferencedInstanceSequence(referenced_sop_class_uid, referenced_sop_instance_uid, code_value, code_meaning,
                               coding_scheme_designator):
    dataset = pydicom.Dataset()
    dataset.add(ReferencedSOPInstanceUID(referenced_sop_instance_uid))
    dataset.add(ReferencedSOPClassUID(referenced_sop_class_uid))
    dataset.add(PurposeOfReferenceCodeSequence(code_value, code_meaning, coding_scheme_designator))

    return pydicom.DataElement((0x0008, 0x114a), "SQ", [dataset])


def MeasuredValueSequence(numeric_value, units, coding_scheme_designator):
    dataset = pydicom.Dataset()
    dataset.add(NumericValue(numeric_value))
    dataset.add(MeasurementUnitsCodeSequence(units, coding_scheme_designator))

    return pydicom.DataElement((0x0040, 0xa300), "SQ", [dataset])


def MeasurementUnitsCodeSequence(units, coding_scheme_designator):
    dataset = pydicom.Dataset()
    dataset.add(CodeValue(units))
    dataset.add(CodeMeaning(units))
    dataset.add(CodingSchemeDesignator(coding_scheme_designator))

    return pydicom.DataElement((0x0040, 0x08ea), "SQ", [dataset])
