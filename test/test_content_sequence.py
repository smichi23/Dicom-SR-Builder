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

import pytest
import grpm_uid
from dicom_sr_builder.sr_tags import ContentSequence, ConceptNameCodeSequence, ConceptCodeSequence, \
    PurposeOfReferenceCodeSequence


@pytest.mark.parametrize('concept_name_code_sequence_dict',
                         [{"CodeValue": "1233", "CodeMeaning": "Test", "CodingSchemeDesignator": "DCM"},
                          {"CodeValue": "22333", "CodeMeaning": "Another Test", "CodingSchemeDesignator": "CRT"}])
def test_concept_name_code_sequence(concept_name_code_sequence_dict):
    name_code_sequence = ConceptNameCodeSequence(concept_name_code_sequence_dict["CodeValue"],
                                                 concept_name_code_sequence_dict["CodeMeaning"],
                                                 concept_name_code_sequence_dict["CodingSchemeDesignator"])
    assert name_code_sequence.value[0].CodeValue == concept_name_code_sequence_dict["CodeValue"]
    assert name_code_sequence.value[0].CodeMeaning == concept_name_code_sequence_dict["CodeMeaning"]
    assert name_code_sequence.value[0].CodingSchemeDesignator == concept_name_code_sequence_dict[
        "CodingSchemeDesignator"]
    assert name_code_sequence.tag == (0x0040, 0xa043)


@pytest.mark.parametrize('concept_code_sequence_dict',
                         [{"CodeValue": "1233", "CodeMeaning": "Test", "CodingSchemeDesignator": "DCM"},
                          {"CodeValue": "22333", "CodeMeaning": "Another Test", "CodingSchemeDesignator": "CRT"}])
def test_concept_code_sequence(concept_code_sequence_dict):
    code_sequence = ConceptCodeSequence(concept_code_sequence_dict["CodeValue"],
                                        concept_code_sequence_dict["CodeMeaning"],
                                        concept_code_sequence_dict["CodingSchemeDesignator"])
    assert code_sequence.value[0].CodeValue == concept_code_sequence_dict["CodeValue"]
    assert code_sequence.value[0].CodeMeaning == concept_code_sequence_dict["CodeMeaning"]
    assert code_sequence.value[0].CodingSchemeDesignator == concept_code_sequence_dict["CodingSchemeDesignator"]
    assert code_sequence.tag == (0x0040, 0xa168)


@pytest.mark.parametrize('content_sequence_dict',
                         [{"RelationshipType": 'HAS CONCEPT MOD',
                           "ValueType": "CODE",
                           "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                       "CodeMeaning": "Test",
                                                       "CodingSchemeDesignator": "DCM"},
                           'ConceptCodeSequence': {"CodeValue": "1233",
                                                   "CodeMeaning": "Test",
                                                   "CodingSchemeDesignator": "DCM"}},
                          {"RelationshipType": 'HAS CONCEPT MOD',
                           "ValueType": "CODE",
                           "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                       "CodeMeaning": "Test",
                                                       "CodingSchemeDesignator": "DCM"},
                           'ConceptCodeSequence': {"CodeValue": "1233",
                                                   "CodeMeaning": "Test",
                                                   "CodingSchemeDesignator": "DCM"},
                           "Value": [{"RelationshipType": 'HAS CONCEPT MOD',
                                      "ValueType": "CODE",
                                      "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                                  "CodeMeaning": "Test",
                                                                  "CodingSchemeDesignator": "DCM"},
                                      'ConceptCodeSequence': {"CodeValue": "1233",
                                                              "CodeMeaning": "Test",
                                                              "CodingSchemeDesignator": "DCM"}},
                                     {"RelationshipType": 'HAS CONCEPT MOD',
                                      "ValueType": "CODE",
                                      "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                                  "CodeMeaning": "Test",
                                                                  "CodingSchemeDesignator": "DCM"},
                                      'ConceptCodeSequence': {"CodeValue": "1233",
                                                              "CodeMeaning": "Test",
                                                              "CodingSchemeDesignator": "DCM"}}
                               ,
                                     {"RelationshipType": 'HAS CONCEPT MOD',
                                      "ValueType": "CODE",
                                      "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                                  "CodeMeaning": "Test",
                                                                  "CodingSchemeDesignator": "DCM"},
                                      'ConceptCodeSequence': {"CodeValue": "1233",
                                                              "CodeMeaning": "Test",
                                                              "CodingSchemeDesignator": "DCM"}}
                                     ]}
                          ])
def test_content_sequence_with_codes(content_sequence_dict):
    dicom_content_sequence = ContentSequence(content_sequence_dict)

    def test_sub_content_sequence(sub_content_sequence, dicom_sub_content_sequence):
        assert sub_content_sequence["RelationshipType"] == dicom_sub_content_sequence.RelationshipType
        assert sub_content_sequence["ValueType"] == dicom_sub_content_sequence.ValueType
        concept_name_seq = ConceptNameCodeSequence(sub_content_sequence["ConceptNameCodeSequence"]["CodeValue"],
                                                   sub_content_sequence["ConceptNameCodeSequence"]["CodeMeaning"],
                                                   sub_content_sequence["ConceptNameCodeSequence"][
                                                       "CodingSchemeDesignator"])
        assert dicom_sub_content_sequence.ConceptNameCodeSequence[0] == concept_name_seq[0]
        concept_code_seq = ConceptCodeSequence(sub_content_sequence["ConceptCodeSequence"]["CodeValue"],
                                               sub_content_sequence["ConceptCodeSequence"]["CodeMeaning"],
                                               sub_content_sequence["ConceptCodeSequence"][
                                                   "CodingSchemeDesignator"])
        assert dicom_sub_content_sequence.ConceptCodeSequence[0] == concept_code_seq[0]
        if "Value" in sub_content_sequence.keys():
            for content_sequence in sub_content_sequence["Value"]:
                test_sub_content_sequence(content_sequence, dicom_sub_content_sequence.ContentSequence[0])

    test_sub_content_sequence(content_sequence_dict, dicom_content_sequence)


@pytest.mark.parametrize('content_sequence_dict',
                         [{"RelationshipType": 'HAS CONCEPT MOD',
                           "ValueType": "CONTAINER",
                           "ContinuityOfContent": "SEPERATE",
                           "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                       "CodeMeaning": "Test",
                                                       "CodingSchemeDesignator": "DCM"},
                           "Value": [{"RelationshipType": 'HAS CONCEPT MOD',
                                      "ValueType": "CODE",
                                      "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                                  "CodeMeaning": "Test",
                                                                  "CodingSchemeDesignator": "DCM"},
                                      'ConceptCodeSequence': {"CodeValue": "1233",
                                                              "CodeMeaning": "Test",
                                                              "CodingSchemeDesignator": "DCM"}
                                      }]},
                          {"RelationshipType": 'HAS CONCEPT MOD',
                           "ValueType": "CONTAINER",
                           "ContinuityOfContent": "SEPERATE",
                           "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                       "CodeMeaning": "Test",
                                                       "CodingSchemeDesignator": "DCM"},
                           "Value": [{"RelationshipType": 'HAS CONCEPT MOD',
                                      "ValueType": "CODE",
                                      "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                                  "CodeMeaning": "Test",
                                                                  "CodingSchemeDesignator": "DCM"},
                                      'ConceptCodeSequence': {"CodeValue": "1233",
                                                              "CodeMeaning": "Test",
                                                              "CodingSchemeDesignator": "DCM"}
                                      },
                                     {"RelationshipType": 'HAS CONCEPT MOD',
                                      "ValueType": "CODE",
                                      "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                                  "CodeMeaning": "Test",
                                                                  "CodingSchemeDesignator": "DCM"},
                                      'ConceptCodeSequence': {"CodeValue": "1233",
                                                              "CodeMeaning": "Test",
                                                              "CodingSchemeDesignator": "DCM"}
                                      },
                                     {"RelationshipType": 'HAS CONCEPT MOD',
                                      "ValueType": "CODE",
                                      "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                                  "CodeMeaning": "Test",
                                                                  "CodingSchemeDesignator": "DCM"},
                                      'ConceptCodeSequence': {"CodeValue": "1233",
                                                              "CodeMeaning": "Test",
                                                              "CodingSchemeDesignator": "DCM"}
                                      }
                                     ]}
                          ])
def test_content_sequence_with_containers(content_sequence_dict):
    dicom_content_sequence = ContentSequence(content_sequence_dict)

    def test_sub_content_sequence(sub_content_sequence, dicom_sub_content_sequence):
        assert sub_content_sequence["RelationshipType"] == dicom_sub_content_sequence.RelationshipType
        assert sub_content_sequence["ValueType"] == dicom_sub_content_sequence.ValueType

        concept_name_seq = ConceptNameCodeSequence(sub_content_sequence["ConceptNameCodeSequence"]["CodeValue"],
                                                   sub_content_sequence["ConceptNameCodeSequence"]["CodeMeaning"],
                                                   sub_content_sequence["ConceptNameCodeSequence"][
                                                       "CodingSchemeDesignator"])
        assert dicom_sub_content_sequence.ConceptNameCodeSequence[0] == concept_name_seq[0]
        if "Value" in sub_content_sequence.keys():
            for content_sequence in sub_content_sequence["Value"]:
                test_sub_content_sequence(content_sequence, dicom_sub_content_sequence.ContentSequence[0])

    test_sub_content_sequence(content_sequence_dict, dicom_content_sequence)


@pytest.mark.parametrize('content_sequence_dict',
                         [{"RelationshipType": 'HAS CONCEPT MOD',
                           "ValueType": "TEXT", "Value": "This is some text",
                           "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                       "CodeMeaning": "Test",
                                                       "CodingSchemeDesignator": "DCM"}
                           },
                          {"RelationshipType": 'HAS CONCEPT MOD',
                           "ValueType": "NUM", "Value": 3,
                           "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                       "CodeMeaning": "Test",
                                                       "CodingSchemeDesignator": "DCM"}
                           },
                          {"RelationshipType": 'HAS CONCEPT MOD',
                           "ValueType": "PNAME", "Value": "The^Guy",
                           "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                       "CodeMeaning": "Test",
                                                       "CodingSchemeDesignator": "DCM"}
                           },
                          {"RelationshipType": 'HAS CONCEPT MOD',
                           "ValueType": "DATE", "Value": "20120302",
                           "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                       "CodeMeaning": "Test",
                                                       "CodingSchemeDesignator": "DCM"}
                           },
                          {"RelationshipType": 'HAS CONCEPT MOD',
                           "ValueType": "DATETIME", "Value": "20200202120000.00000",
                           "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                       "CodeMeaning": "Test",
                                                       "CodingSchemeDesignator": "DCM"}
                           },
                          {"RelationshipType": 'HAS CONCEPT MOD',
                           "ValueType": "TIME", "Value": "120000.00000",
                           "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                       "CodeMeaning": "Test",
                                                       "CodingSchemeDesignator": "DCM"}
                           },
                          {"RelationshipType": 'HAS CONCEPT MOD',
                           "ValueType": "UIDREF", "Value": grpm_uid.generate_uid(),
                           "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                       "CodeMeaning": "Test",
                                                       "CodingSchemeDesignator": "DCM"}
                           }
                          ])
def test_content_sequencewith_basic_types(content_sequence_dict):
    dicom_content_sequence = ContentSequence(content_sequence_dict)
    value_type = content_sequence_dict["ValueType"]
    concept_name_seq = ConceptNameCodeSequence(content_sequence_dict["ConceptNameCodeSequence"]["CodeValue"],
                                               content_sequence_dict["ConceptNameCodeSequence"]["CodeMeaning"],
                                               content_sequence_dict["ConceptNameCodeSequence"][
                                                   "CodingSchemeDesignator"])
    assert dicom_content_sequence.ConceptNameCodeSequence[0] == concept_name_seq[0]
    assert dicom_content_sequence.ValueType

    if value_type == "TEXT":
        print(dicom_content_sequence)
        assert dicom_content_sequence.TextValue == content_sequence_dict["Value"]
    elif value_type == "NUM":
        assert dicom_content_sequence.NumericValue == content_sequence_dict["Value"]
    elif value_type == "PNAME":
        assert dicom_content_sequence.PersonName == content_sequence_dict["Value"]
    elif value_type == "DATE":
        assert dicom_content_sequence.Date == content_sequence_dict["Value"]
    elif value_type == "DATETIME":
        assert dicom_content_sequence.DateTime == content_sequence_dict["Value"]
    elif value_type == "UIDREF":
        assert dicom_content_sequence.UID == content_sequence_dict["Value"]
    """
    elif value_type == "IMAGE":
        assert dicom_content_sequence.ReferencedSOPSequence[0].ReferencedSOPClassUID == content_sequence_dict["Value"][
            "ReferencedSOPClassUID"]
        assert dicom_content_sequence.ReferencedSOPSequence[0].ReferencedSOPInstanceUID == \
               content_sequence_dict["Value"]["ReferencedSOPInstanceUID"]
        assert dicom_content_sequence.ReferencedSOPSequence[0].ReferencedSOPInstanceUID == \
               content_sequence_dict["Value"]["ReferencedSOPInstanceUID"]

        dataset.add(ReferencedInstanceSequence(value["ReferencedSOPClassUID"],
                                               value["ReferencedSOPInstanceUID"],
                                               value["PurposeOfReferenceCodeSequence"]["CodeValue"],
                                               value["PurposeOfReferenceCodeSequence"]["CodeMeaning"],
                                               value["PurposeOfReferenceCodeSequence"]["CodeSchemeDesignator"],
                                               ))
    """


