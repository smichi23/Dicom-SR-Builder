"""
Underclass that respect the ConceptNameCodeSequence and ConceptCodeSequence
"""


class CodeSequence_generator:
    def __init__(self, nCodeValue=None, nCodingSchemeDesignator=None, nCodeMeaning=None):
        self.CodeValue = nCodeValue
        self.CodingSchemeDesignator = nCodingSchemeDesignator
        self.CodeMeaning = nCodeMeaning

    def __str__(self):
        CodeValue_string = "CodeValue: " + str(self.CodeValue)
        CodeMeaning_string = "CodeMeaning: " + str(self.CodeMeaning)
        CodingSchemeDesignator_string = "CodingSchemeDesignator: " + str(self.CodingSchemeDesignator)
        return CodeValue_string + '\t' + CodeMeaning_string + '\t' + CodingSchemeDesignator_string

    def GetCodeValue(self):
        return self.CodeValue

    def GetCodeMeaning(self):
        return self.CodeMeaning

    def GetCodingSchemeDesignator(self):
        return self.CodingSchemeDesignator

    def BuildDictionary(self):
        dictionary = {"CodeValue": self.CodeValue,
                      "CodingSchemeDesignator": self.CodingSchemeDesignator,
                      "CodeMeaning": self.CodeMeaning}
        return dictionary


''' 
Wrapper use to generate the dictionary for SR type CODE
'''


class CODE_generator:
    def __init__(self, nRelationshipType=None, nConceptNameCodeSequence=None,
                 nConceptCodeSequence=None, nValue=None):
        self.ValueType = 'CODE'
        self.RelationshipType = nRelationshipType
        self.ConceptNameCodeSequence = nConceptNameCodeSequence
        self.ConceptCodeSequence = nConceptCodeSequence
        if nValue is not None:
            if isinstance(nValue, list):
                self.Value = nValue
            else:
                self.Value = [nValue]
        else:
            self.Value = nValue

    def __str__(self):
        RelationshipType_string = "RelationshipType: " + str(self.RelationshipType)
        ValueType_string = "ValueType: " + str(self.ValueType)
        Value_string = "Value: " + str(self.Value)
        ConceptNameCodeSequence_string = "ConceptNameCodeSequence: " + str(self.ConceptNameCodeSequence)
        ConceptCodeSequence_string = "ConceptCodeSequence " + str(self.ConceptCodeSequence)
        return RelationshipType_string + '\t' + ValueType_string + '\t' + Value_string + '\t' + ConceptNameCodeSequence_string + '\t' + ConceptCodeSequence_string

    def GetRelationshipType(self):
        return self.RelationshipType

    def GetValueType(self):
        return self.ValueType

    def GetValue(self):
        return self.Value

    def GetConceptNameCodeSequence(self):
        return self.ConceptNameCodeSequence

    def GetConceptCodeSequence(self):
        return self.ConceptCodeSequence

    def BuildDictionary(self):
        Dict_ConceptNameCodeSequence = self.ConceptNameCodeSequence.BuildDictionary()
        dictionary = {"RelationshipType": self.RelationshipType,
                      "ValueType": self.ValueType,
                      "ConceptNameCodeSequence": Dict_ConceptNameCodeSequence}
        if self.ConceptCodeSequence != None:
            Dict_ConceptCodeSequence = self.ConceptCodeSequence.BuildDictionary()
            dictionary["ConceptCodeSequence"] = Dict_ConceptCodeSequence

        if self.Value != None:
            if isinstance(self.Value, list):
                Value = []
                for i in self.Value:
                    temp_dict = i.BuildDictionary()
                    Value.append(temp_dict)
            else:
                if not isinstance(self.Value, (float, int, str, list)):
                    Value = [self.Value.BuildDictionary()]
                else:
                    Value = self.Value
            dictionary["Value"] = Value
        return dictionary


''' 
Wrapper use to generate the dictionary for SR type CONTRAINER
'''


class CONTAINER_generator:
    def __init__(self, nRelationshipType=None, nValue=None,
                 nConceptNameCodeSequence=None, nContinuityOfContent=None):
        self.ValueType = 'CONTAINER'
        self.RelationshipType = nRelationshipType
        if isinstance(nValue, dict):
            nValue = [nValue]
        self.Value = nValue
        self.ConceptNameCodeSequence = nConceptNameCodeSequence
        self.ContinuityOfContent = nContinuityOfContent

    def __str__(self):
        RelationshipType_string = "RelationshipType: " + str(self.RelationshipType)
        ValueType_string = "ValueType: " + str(self.ValueType)
        Value_string = "Value: " + str(self.Value)
        ConceptNameCodeSequence_string = "ConceptNameCodeSequence: " + str(self.ConceptNameCodeSequence)
        ContinuityOfContent_string = "ContinuityOfContent " + str(self.ContinuityOfContent)
        return RelationshipType_string + '\t' + ValueType_string + '\t' + Value_string + '\t' + ConceptNameCodeSequence_string + '\t' + ContinuityOfContent_string

    def GetRelationshipType(self):
        return self.RelationshipType

    def GetValueType(self):
        return self.ValueType

    def GetValue(self):
        return self.Value

    def GetConceptNameCodeSequence(self):
        return self.ConceptNameCodeSequence

    def GetContinuityOfContent(self):
        return self.ContinuityOfContent

    def BuildDictionary(self):
        if isinstance(self.Value, list):
            Value = []
            for i in self.Value:
                temp_dict = i.BuildDictionary()
                Value.append(temp_dict)
        else:
            if not isinstance(self.Value, (float, int, str, list)):
                Value = [self.Value.BuildDictionary()]
            else:
                Value = self.Value
        Dict_ConceptNameCodeSequence = self.ConceptNameCodeSequence.BuildDictionary()
        dictionary = {"ValueType": self.ValueType,
                      "Value": Value,
                      "ConceptNameCodeSequence": Dict_ConceptNameCodeSequence,
                      "ContinuityOfContent": self.ContinuityOfContent}
        if self.RelationshipType != None:
            dictionary["RelationshipType"] = self.RelationshipType
        return dictionary


''' 
Wrapper use to generate the dictionary for SR type TEXT
'''


class TEXT_generator:
    def __init__(self, nRelationshipType=None, nValue=None,
                 nConceptNameCodeSequence=None):
        self.ValueType = 'TEXT'
        self.RelationshipType = nRelationshipType
        if isinstance(nValue, dict):
            nValue = [nValue]
        self.Value = nValue
        self.ConceptNameCodeSequence = nConceptNameCodeSequence

    def __str__(self):
        RelationshipType_string = "RelationshipType: " + str(self.RelationshipType)
        ValueType_string = "ValueType: " + str(self.ValueType)
        Value_string = "Value: " + str(self.Value)
        ConceptNameCodeSequence_string = "ConceptNameCodeSequence: " + str(self.ConceptNameCodeSequence)
        return RelationshipType_string + '\t' + ValueType_string + '\t' + Value_string + '\t' + ConceptNameCodeSequence_string

    def GetRelationshipType(self):
        return self.RelationshipType

    def GetValueType(self):
        return self.ValueType

    def GetValue(self):
        return self.Value

    def GetConceptNameCodeSequence(self):
        return self.ConceptNameCodeSequence

    def BuildDictionary(self):
        if isinstance(self.Value, list):
            Value = []
            for i in self.Value:
                temp_dict = i.BuildDictionary()
                Value.append(temp_dict)
        else:
            if not isinstance(self.Value, (float, int, str, list)):
                Value = [self.Value.BuildDictionary()]
            else:
                Value = self.Value
        Dict_ConceptNameCodeSequence = self.ConceptNameCodeSequence.BuildDictionary()
        dictionary = {"RelationshipType": self.RelationshipType,
                      "ValueType": self.ValueType,
                      "Value": Value,
                      "ConceptNameCodeSequence": Dict_ConceptNameCodeSequence}
        return dictionary


class NUM_generator:
    def __init__(self, nRelationshipType=None, nConceptNameCodeSequence=None,
                 nMeasurementUnitsCodeSequence=None, nValue=None):
        self.ValueType = 'NUM'
        self.RelationshipType = nRelationshipType
        self.ConceptNameCodeSequence = nConceptNameCodeSequence
        self.MeasurementUnitsCodeSequence = nMeasurementUnitsCodeSequence
        self.Value = nValue

    def GetRelationshipType(self):
        return self.RelationshipType

    def GetValueType(self):
        return self.ValueType

    def GetValue(self):
        return self.Value

    def GetConceptNameCodeSequence(self):
        return self.ConceptNameCodeSequence

    def GetConceptCodeSequence(self):
        return self.MeasurementUnitsCodeSequence

    def BuildDictionary(self):
        Dict_ConceptNameCodeSequence = self.ConceptNameCodeSequence.BuildDictionary()
        dictionary = {"RelationshipType": self.RelationshipType,
                      "ValueType": self.ValueType,
                      "ConceptNameCodeSequence": Dict_ConceptNameCodeSequence}
        if self.MeasurementUnitsCodeSequence is not None:
            Dict_MeasurementUnitsCodeSequence = self.MeasurementUnitsCodeSequence.BuildDictionary()
            dictionary["MeasurementUnitsCodeSequence"] = Dict_MeasurementUnitsCodeSequence
        if self.Value != None:
            dictionary["Value"] = self.Value

        return dictionary



from pprint import pprint

from dicom_sr_builder.sr_builder import SRBuilder

import logging

import os
import sys
import time
from datetime import date

"""
def logs_file_setup(level=logging.INFO):
    today = date.today()
    timestamp = str(time.time()).replace('.', '')
    logs_dir = f"logs/logs-{today.strftime('%d-%m-%Y')}"
    logs_file = f'{logs_dir}/{timestamp}.log'
    os.makedirs(logs_dir, exist_ok=True)
    logging.basicConfig(filename=logs_file, filemode='w+', level=level)
    handler = logging.StreamHandler(sys.stdout)
    logging.getLogger().addHandler(handler)

logs_file_setup()
"""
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
