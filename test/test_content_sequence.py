"""
from datetime import datetime

import pydicom
import pytest
import os
import numpy as np

from test.root import TEST_ROOT
from sr_builder import SRBuilder
from sr_tags import ContentSequence


@pytest.mark.parametrize('',
                         [((),
                           (16, 1.0, "PLAN", "PHYSICAL", "GY", r"1\0\0\0\1\0", r"0\0\0", "", "", "")),
                          ((32,),
                           (32, 1.0, "PLAN", "PHYSICAL", "GY", r"1\0\0\0\1\0", r"0\0\0", "", "", "")),
                          ((32, 2.0),
                           (32, 2.0, "PLAN", "PHYSICAL", "GY", r"1\0\0\0\1\0", r"0\0\0", "", "", "")),
                          ((32, 2.0, "BEAM"),
                           (32, 2.0, "BEAM", "PHYSICAL", "GY", r"1\0\0\0\1\0", r"0\0\0", "", "", "")),
                          ((32, 2.0, "BEAM", "ERROR"),
                           (32, 2.0, "BEAM", "ERROR", "GY", r"1\0\0\0\1\0", r"0\0\0", "", "", "")),
                          ((32, 2.0, "BEAM", "ERROR", "RELATIVE"),
                           (32, 2.0, "BEAM", "ERROR", "RELATIVE", r"1\0\0\0\1\0", r"0\0\0", "", "", "")),
                          ((32, 2.0, "BEAM", "ERROR", "RELATIVE", r"0\0\1\0\1\0"),
                           (32, 2.0, "BEAM", "ERROR", "RELATIVE", r"0\0\1\0\1\0", r"0\0\0", "", "", "")),
                          ((32, 2.0, "BEAM", "ERROR", "RELATIVE", r"0\0\1\0\1\0", r"50\50\50"),
                           (32, 2.0, "BEAM", "ERROR", "RELATIVE", r"0\0\1\0\1\0", r"50\50\50", "", "", "")),
                          ((32, 2.0, "BEAM", "ERROR", "RELATIVE", r"0\0\1\0\1\0", r"50\50\50", "Comment"),
                           (32, 2.0, "BEAM", "ERROR", "RELATIVE", r"0\0\1\0\1\0", r"50\50\50", "Comment", "", "")),
                          ((32, 2.0, "BEAM", "ERROR", "RELATIVE", r"0\0\1\0\1\0", r"50\50\50", "Comment", "['P', 'F']"),
                           (32, 2.0, "BEAM", "ERROR", "RELATIVE", r"0\0\1\0\1\0", r"50\50\50", "Comment", "['P', 'F']",
                            "")),
                          ((32, 2.0, "BEAM", "ERROR", "RELATIVE", r"0\0\1\0\1\0", r"50\50\50", "Comment", "['P', 'F']",
                            "Python"),
                           (32, 2.0, "BEAM", "ERROR", "RELATIVE", r"0\0\1\0\1\0", r"50\50\50", "Comment", "['P', 'F']",
                            "Python")),
                          ],
                         indirect=["rt_dose_builder"])
def test_constructor_valid(rt_dose_builder, expected_attributes):
    assert rt_dose_builder.bits_allocated == expected_attributes[0]
    assert rt_dose_builder.dose_grid_scaling == expected_attributes[1]
    assert rt_dose_builder.dose_summation_type == expected_attributes[2]
    assert rt_dose_builder.dose_type == expected_attributes[3]
    assert rt_dose_builder.dose_units == expected_attributes[4]
    assert rt_dose_builder.image_orientation_patient == expected_attributes[5]
    assert rt_dose_builder.image_position_patient == expected_attributes[6]
    assert rt_dose_builder.dose_comment == expected_attributes[7]
    assert rt_dose_builder.patient_orientation == expected_attributes[8]
    assert rt_dose_builder.software == expected_attributes[9]


@pytest.mark.parametrize('voxel_size, expected_voxel', [([0.2, 0.5, 0.6], (0.6, "0.5\\0.2")),
                                                        ([1, 3, 4], (4, "3\\1")),
                                                        ((0.2, 0.5, 0.6), (0.6, "0.5\\0.2"))])
@pytest.mark.parametrize('rt_dose_builder, dose_map, axis_z_y_x, convert_to_int, expected_dose_grid, scaling_factor',
                         [((16,), ((40, 45, 50), 100, np.int16), True, False,
                           (100 * np.ones((40, 45, 50))).astype(dtype=np.uint16), 1.0),
                          ((32,), ((40, 45, 50), 100, np.int16), True, False,
                           (100 * np.ones((40, 45, 50))).astype(dtype=np.uint32), 1.0),
                          ((32,), ((50, 45, 40), 1000, np.int16), False, False,
                           (1000 * np.ones((40, 45, 50))).astype(dtype=np.uint32), 1.0),
                          ((32,), ((50, 45, 40), 0.0001, np.float32), False, True,
                           (np.ones((40, 45, 50))).astype(dtype=np.uint32), 0.0001)
                          ],
                         indirect=["rt_dose_builder", "dose_map"])
def test_add_dose_grid(rt_dose_builder, dose_map, voxel_size, axis_z_y_x, convert_to_int,
                       expected_dose_grid, expected_voxel, scaling_factor):
    rt_dose_builder.add_dose_grid(dose_map, voxel_size, axis_z_y_x, convert_to_int)

    assert np.array_equal(rt_dose_builder.pixel_data, expected_dose_grid)
    assert rt_dose_builder.slice_thickness == expected_voxel[0]
    assert rt_dose_builder.pixel_spacing == expected_voxel[1]
    assert rt_dose_builder.nbr_of_rows == expected_dose_grid.shape[1]
    assert rt_dose_builder.nbr_of_columns == expected_dose_grid.shape[2]
    assert rt_dose_builder.nbr_of_frames == expected_dose_grid.shape[0]
    assert rt_dose_builder.pixel_data.dtype == expected_dose_grid.dtype
    assert rt_dose_builder.dose_grid_scaling == scaling_factor

"""