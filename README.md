## Dicom SR Builder

The goal of this library is to provide a tool to easily create DICOM SR files. In the library, the SRBuilder class
serve as a tool to create a DICOM SR file from a dictionary representing the content sequence of the SR. The content
sequence is a tree structure that can be represented by a Python dictionary. The challenging part is to corectly
conceive a content sequence that is valid according to the DICOM standard. That is why a set of classes are provided
to facilitate the creation of a valid content sequence. These classes are contained in the content_sequence_generator
module.


## License

The Dicom SR Builder code (all pieces of code associated with the egs_brachy code system)
is copyrighted Samuel Ouellet. MCDose2Dicom is distributed as free software according to the terms
of the GNU Affero General Public License as published by the Free Software
Foundation, either version 3 of the License, or (at your option), any later
version (http://www.gnu.org/licenses/).

## Documentation
*Please note that the following documentation was automatically translated from french
text using DeepL. It may contain some errors.

In many cases, additional information are produced, which may not fit in any of the existing type of DICOM files.
In these cases, DICOM Structured Reports (SR) are may offer a well-structured and DICOM compatible option. DICOM SR
are mainly used to add additional context to diagnostic images for clinical trials and in diagnostic imaging reporting. 
Nevertheless, their flexible content-relationship tree structure can also be used to store important information related to the generation of data.

Thus, this library is designed to facilitate the creation of DICOM SR. Since the structure of an SR can vary
enormously from one situation to another, the SRBuilder class contained in the sr_builder module only takes a 
Python dictionary representing the tree structure of the DICOM SR. Considering that building this dictionary can
be a complex task for a user less familiar with SR, the content_sequence_generator module offers object-oriented
tools to facilitate the creation of different types of SR sequences. These include classes for basic types such as
codes, containers, text and numbers. All the user has to do is build his hierarchy from the various classes and then
use the BuildDictionary method of the root object to obtain the dictionary required to use the SRBuilder class.


### Usage

Here an example of how to create the content sequence of a DICOM SR file:

```python   

from pprint import pprint

from dicom_sr_builder.sr_builder import SRBuilder
from dicom_sr_builder.content_sequence_generator import *

import logging

import os
import sys
import time
from datetime import date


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
# This should match the following hard coded dictionary:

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
```
Using that dictionary, one can create a DICOM SR file using SRBuilder object.



## Installation

To install this package, one can simply use the following command:

```bash
pip install git+https://gitlab.chudequebec.ca/sam23dicom-sr-builder.git
```
Please note that this package was developped using Python 3.8. It is not guaranteed to work with other versions of Python.

To run the tests, one can use the following command:

```bash
pytest test
```

## Contact

For more information about Dicom SR Builder please contact:

- Samuel Ouellet <samuel.ouellet.10@ulaval.ca>
- Luc Beaulieu <luc.beaulieu@phy.ulaval.ca>

## Citing Dicom SR Builder

Citations of Dicom SR Builder use the following reference:

Ouellet, S. et al. A Monte Carlo dose recalculation pipeline for durable datasets: an I-125 LDR prostate brachytherapy use case.   Physics in Medicine & Biology 68, 235001 (2023).

## Reporting Bugs

Please report any issues you find using the [issue
tracker on GitLab](https://gitlab.chudequebec.ca/sam23/dicom-sr-builder/-/issues)

## Contributing to Dicom SR Builder

Bug fixes and additional features are welcomed via pull requests on
Gitlab.

## Commit history (change log)

The complete commit history (i.e., change log) can be consulted https://gitlab.chudequebec.ca/sam23/dicom-sr-builder/-/commits/master.