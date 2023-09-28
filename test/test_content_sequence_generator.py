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

from pprint import pprint

import pytest

from dicom_sr_builder.sr_builder import SRBuilder
from dicom_sr_builder.content_sequence_generator import CodeSequence_generator, CODE_generator, CONTAINER_generator, \
    TEXT_generator

import logging

import os
import sys
import time
from datetime import date


# def logs_file_setup(level=logging.INFO):
#     today = date.today()
#     timestamp = str(time.time()).replace('.', '')
#     logs_dir = f"logs/logs-{today.strftime('%d-%m-%Y')}"
#     logs_file = f'{logs_dir}/{timestamp}.log'
#     os.makedirs(logs_dir, exist_ok=True)
#     logging.basicConfig(filename=logs_file, filemode='w+', level=level)
#     handler = logging.StreamHandler(sys.stdout)
#     logging.getLogger().addHandler(handler)
#
#
# logs_file_setup()


@pytest.mark.parametrize('code_value',
                         ["111233", "QT-12345", "12 3467"])
@pytest.mark.parametrize('coding_scheme_designator',
                         ["DCM", "the_sr_style", "CRT"])
@pytest.mark.parametrize('code_meaning',
                         ["nothing", "everything", "one thing"])
def test_CodeSequence_generator(code_value, coding_scheme_designator, code_meaning):
    code_sequence = CodeSequence_generator(code_value, coding_scheme_designator, code_meaning)
    assert code_sequence.GetCodeValue() == code_value
    assert code_sequence.GetCodeMeaning() == code_meaning
    assert code_sequence.GetCodingSchemeDesignator() == coding_scheme_designator
    assert SRBuilder.is_code_sequence_valid(code_sequence.BuildDictionary())
    assert code_sequence.BuildDictionary() == {"CodeValue": code_value,
                                               "CodingSchemeDesignator": coding_scheme_designator,
                                               "CodeMeaning": code_meaning}


@pytest.fixture
def code_sequence_fixture(request):
    return CodeSequence_generator(request.param[0], request.param[1], request.param[2])


@pytest.mark.parametrize('relationship_type',
                         ["CONTAINS", "HAS OBS CONTEXT", "HAS CONCEPT MOD", "HAS PROPERTIES", "HAS ACQ CONTEXT",
                          "INFERRED FROM", "SELECTED FROM"])
@pytest.mark.parametrize('value',
                         ["Some Text", "Some text\n", "WOW"])
@pytest.mark.parametrize('code_sequence_fixture',
                         [("111233", "DCM", "nothing"), ("QT-12345", "CRT", "everything")],
                         indirect=["code_sequence_fixture"])
def test_TEXT_generator(relationship_type, value, code_sequence_fixture):
    text_sequence = TEXT_generator(relationship_type, value, code_sequence_fixture)
    assert text_sequence.GetRelationshipType() == relationship_type
    assert text_sequence.GetValue() == value
    assert text_sequence.GetValueType() == "TEXT"
    assert text_sequence.GetConceptNameCodeSequence() == code_sequence_fixture
    assert SRBuilder.is_code_sequence_valid(text_sequence.GetConceptNameCodeSequence().BuildDictionary())
    assert SRBuilder.is_content_sequence_valid(text_sequence.BuildDictionary(), False)


@pytest.fixture
def text_sequence_fixture(request):
    if request.param is None:
        return None
    else:
        return TEXT_generator(request.param[0], request.param[1], CodeSequence_generator(request.param[2],
                                                                                         request.param[3],
                                                                                         request.param[4]))


@pytest.fixture
def code_concept_sequence_fixture(request):
    return CodeSequence_generator(request.param[0], request.param[1], request.param[2])


@pytest.mark.parametrize('relationship_type',
                         ["CONTAINS", "HAS OBS CONTEXT", "HAS CONCEPT MOD", "HAS PROPERTIES", "HAS ACQ CONTEXT",
                          "INFERRED FROM", "SELECTED FROM"])
@pytest.mark.parametrize('text_sequence_fixture',
                         [("CONTAINS", "Some Text", "111233", "DCM", "nothing"),
                          ("SELECTED FROM", "WOW", "QT-12345", "CRT", "everything"),
                          None],
                         indirect=["text_sequence_fixture"])
@pytest.mark.parametrize('code_sequence_fixture',
                         [("111233", "DCM", "nothing"), ("QT-12345", "CRT", "everything")],
                         indirect=["code_sequence_fixture"])
@pytest.mark.parametrize('code_concept_sequence_fixture',
                         [("111233", "DCM", "nothing"), ("QT-12345", "CRT", "everything")],
                         indirect=["code_concept_sequence_fixture"])
def test_CODE_generator(relationship_type, code_concept_sequence_fixture, code_sequence_fixture, text_sequence_fixture):
    code_sequence = CODE_generator(relationship_type, code_sequence_fixture, code_concept_sequence_fixture,
                                   text_sequence_fixture)
    assert code_sequence.GetRelationshipType() == relationship_type
    if text_sequence_fixture is not None:
        assert code_sequence.GetValue() == [text_sequence_fixture]
    else:
        assert code_sequence.GetValue() is None
    assert code_sequence.GetValueType() == "CODE"
    assert code_sequence.GetConceptNameCodeSequence() == code_sequence_fixture
    assert code_sequence.GetConceptCodeSequence() == code_concept_sequence_fixture
    assert SRBuilder.is_code_sequence_valid(code_sequence.GetConceptNameCodeSequence().BuildDictionary())
    assert SRBuilder.is_code_sequence_valid(code_sequence.GetConceptCodeSequence().BuildDictionary())
    assert SRBuilder.is_content_sequence_valid(code_sequence.BuildDictionary(), False)


D = CodeSequence_generator('121058', 'DCM', 'Procedure reported')
ContentSequence_Item_1 = CODE_generator('HAS CONCEPT MOD', D,
                                        CodeSequence_generator('P5-08000', 'SRT', 'Computed Tomography X-Ray'),
                                        CODE_generator('HAS CONCEPT MOD',
                                                       CodeSequence_generator('G_C0E8', 'SRT', 'Has Intent'),
                                                       CodeSequence_generator('R-408C3', 'SRT', 'Diagnostic Intent')))
A = ContentSequence_Item_1.BuildDictionary()
pprint(A)
print(SRBuilder.is_code_sequence_valid(A['ConceptCodeSequence']))
print(SRBuilder.is_content_sequence_valid(A, False))

Z = CodeSequence_generator('11', 'DCM', 'First Level')
Y = CodeSequence_generator('1233', 'DCM', '123')
X = TEXT_generator('They are really close', 'This is some text', Y)
W = CONTAINER_generator('They are really close', X, Z, 'SEPERATE')

V = CodeSequence_generator('1233', 'DCM', 'Test')
U = TEXT_generator('They are really close', 'This is some text', V)

T = CodeSequence_generator('11', 'DCM', 'First Level')
S = CONTAINER_generator('They are really close', [U, W], T, 'SEPERATE')

New_dict = S.BuildDictionary()
pprint(New_dict)

B = {"ValueType": "CONTAINER",
     "ConceptNameCodeSequence": {"CodeValue": "11", "CodeMeaning": "First Level",
                                 "CodingSchemeDesignator": "DCM"},
     "ContinuityOfContent": "SEPERATE",
     "Value": [{"RelationshipType": 'They are really close',
                "ContinuityOfContent": "SEPERATE",
                "ValueType": "CONTAINER",
                "ConceptNameCodeSequence": {"CodeValue": "1233", "CodeMeaning": "Test",
                                            "CodingSchemeDesignator": "DCM"},
                'Value': [{"RelationshipType": 'They are really close',
                           "ValueType": "CONTAINER",
                           "ContinuityOfContent": "SEPERATE",
                           "ConceptNameCodeSequence": {"CodeValue": "11",
                                                       "CodeMeaning": "First Level",
                                                       "CodingSchemeDesignator": "DCM"},
                           "Value": [{"RelationshipType": 'They are really close',
                                      "ValueType": "TEXT",
                                      "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                                  "CodeMeaning": "Test",
                                                                  "CodingSchemeDesignator": "DCM"},
                                      'Value': "This is some text"}]},
                          {"RelationshipType": 'They are really close',
                           "ValueType": "CONTAINER",
                           "ContinuityOfContent": "SEPERATE",
                           "ConceptNameCodeSequence": {"CodeValue": "11",
                                                       "CodeMeaning": "First Level",
                                                       "CodingSchemeDesignator": "DCM"},
                           "Value": [{"RelationshipType": 'They are really close',
                                      "ValueType": "TEXT",
                                      "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                                  "CodeMeaning": "Test",
                                                                  "CodingSchemeDesignator": "DCM"},
                                      'Value': "This is some text"}]},
                          {"RelationshipType": 'They are really close',
                           "ValueType": "CONTAINER",
                           "ContinuityOfContent": "SEPERATE",
                           "Value": [{"RelationshipType": 'They are really close',
                                      "ValueType": "TEXT",
                                      "ConceptNameCodeSequence": {"CodeValue": "1233",
                                                                  "CodeMeaning": "123",
                                                                  "CodingSchemeDesignator": "DCM"},
                                      'Value': "This is some text"}],
                           "ConceptNameCodeSequence": {"CodeValue": "11",
                                                       "CodeMeaning": "First Level",
                                                       "CodingSchemeDesignator": "DCM"}}]}]}
print(B)
