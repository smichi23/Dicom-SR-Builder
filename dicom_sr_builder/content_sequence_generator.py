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

class CodeSequence_generator:
    """
    Underclass that respect the ConceptNameCodeSequence and ConceptCodeSequence
    """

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


class CODE_generator:
    '''
    Wrapper use to generate the dictionary for SR type CODE
    '''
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


class CONTAINER_generator:
    '''
    Wrapper use to generate the dictionary for SR type CONTRAINER
    '''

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


class TEXT_generator:
    '''
    Wrapper use to generate the dictionary for SR type TEXT
    '''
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
