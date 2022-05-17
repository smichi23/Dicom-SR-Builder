from datetime import datetime

import pydicom
import pytest
import os
import numpy as np

from test.root import TEST_ROOT
from dicom-sr-builder


@pytest.fixture
def dose_map(request):
    return (np.ones(request.param[0]) * request.param[1]).astype(dtype=request.param[2])


@pytest.fixture
def rt_dose_builder(request) -> RTDoseBuilder:
    return RTDoseBuilder(*request.param)


@pytest.mark.parametrize('rt_dose_builder, expected_attributes',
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


@pytest.mark.parametrize('rt_dose_builder, expected_attributes',
                         [((),
                           (16, 1.0, "PLAN", "PHYSICAL", "GY", [1, 0, 0, 0, 1, 0], [0, 0, 0], "", "", "")),
                          ((32,),
                           (32, 1.0, "PLAN", "PHYSICAL", "GY", [1, 0, 0, 0, 1, 0], [0, 0, 0], "", "", "")),
                          ((32, 2.0),
                           (32, 2.0, "PLAN", "PHYSICAL", "GY", [1, 0, 0, 0, 1, 0], [0, 0, 0], "", "", "")),
                          ((32, 2.0, "BEAM"),
                           (32, 2.0, "BEAM", "PHYSICAL", "GY", [1, 0, 0, 0, 1, 0], [0, 0, 0], "", "", "")),
                          ((32, 2.0, "BEAM", "ERROR"),
                           (32, 2.0, "BEAM", "ERROR", "GY", [1, 0, 0, 0, 1, 0], [0, 0, 0], "", "", "")),
                          ((32, 2.0, "BEAM", "ERROR", "RELATIVE"),
                           (32, 2.0, "BEAM", "ERROR", "RELATIVE", [1, 0, 0, 0, 1, 0], [0, 0, 0], "", "", "")),
                          ((32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0]),
                           (32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0], [0, 0, 0], "", "", "")),
                          ((32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0], [50, 50, 50]),
                           (32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0], [50, 50, 50], "", "", "")),
                          ((32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0], [50, 50, 50], "Comment"),
                           (32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0], [50, 50, 50], "Comment", "", "")),
                          ((32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0], [50, 50, 50], "Comment",
                            "['P', 'F']"),
                           (32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0], [50, 50, 50], "Comment",
                            "['P', 'F']", "")),
                          ((32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0], [50, 50, 50], "Comment",
                            "['P', 'F']", "Python"),
                           (32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0], [50, 50, 50], "Comment",
                            "['P', 'F']", "Python")),
                          ],
                         indirect=["rt_dose_builder"])
def test_apply_metadata_to_rt_dose(rt_dose_builder, expected_attributes):
    rt_dose_builder.add_dose_grid(0.001 * np.ones((10, 10, 10), dtype=np.float16), [1, 2, 3], convert_to_int=True)
    rt_dose_builder.build()
    current_date = datetime.now()

    assert rt_dose_builder.rt_dose.BitsAllocated == expected_attributes[0]
    assert rt_dose_builder.rt_dose.BitsAllocated == expected_attributes[0]
    assert rt_dose_builder.rt_dose.HighBit == expected_attributes[0] - 1
    assert rt_dose_builder.rt_dose.PixelRepresentation == 0
    assert rt_dose_builder.rt_dose.DoseGridScaling == expected_attributes[1] * 0.001
    assert rt_dose_builder.rt_dose.DoseSummationType == expected_attributes[2]
    assert rt_dose_builder.rt_dose.DoseType == expected_attributes[3]
    assert rt_dose_builder.rt_dose.DoseUnits == expected_attributes[4]
    assert rt_dose_builder.rt_dose.ImageOrientationPatient == expected_attributes[5]
    assert rt_dose_builder.rt_dose.ImagePositionPatient == expected_attributes[6]
    assert rt_dose_builder.rt_dose.DoseComment == expected_attributes[7]
    assert rt_dose_builder.rt_dose.PatientOrientation == expected_attributes[8]
    assert rt_dose_builder.rt_dose.SoftwareVersions == expected_attributes[9]

    # Verifying default values
    assert rt_dose_builder.rt_dose.PatientName == "Unknown^Unknown"
    assert rt_dose_builder.rt_dose.PatientBirthDate == current_date.strftime('%Y%m%d')
    assert rt_dose_builder.rt_dose.PatientSex == "O"
    assert rt_dose_builder.rt_dose.StudyDate == current_date.strftime('%Y%m%d')
    assert rt_dose_builder.rt_dose.AccessionNumber == ""
    assert rt_dose_builder.rt_dose.ReferringPhysicianName == "Unknown^Unknown"
    assert rt_dose_builder.rt_dose.StudyID == ""
    assert rt_dose_builder.rt_dose.StudyDescription == ''
    assert rt_dose_builder.rt_dose.InstitutionName == ""
    assert rt_dose_builder.rt_dose.SeriesDescription == ""
    assert rt_dose_builder.rt_dose.SeriesDate == current_date.strftime('%Y%m%d')
    assert rt_dose_builder.rt_dose.Modality == 'RTDOSE'
    assert rt_dose_builder.rt_dose.OperatorsName == "Unknown^Unknown"
    assert rt_dose_builder.rt_dose.SeriesNumber == 1
    assert rt_dose_builder.rt_dose.PositionReferenceIndicator == ''
    assert rt_dose_builder.rt_dose.InstanceCreationDate == current_date.strftime('%Y%m%d')
    assert rt_dose_builder.rt_dose.Manufacturer == ''
    assert rt_dose_builder.rt_dose.InstanceNumber == 1
    assert rt_dose_builder.rt_dose.ContentDate == current_date.strftime('%Y%m%d')
    assert rt_dose_builder.rt_dose.SamplesPerPixel == 1
    assert rt_dose_builder.rt_dose.PhotometricInterpretation == 'MONOCHROME2'


@pytest.mark.parametrize('voxel_size, expected_voxel', [([0.2, 0.5, 0.6], (0.6, [0.5, 0.2])),
                                                        ([1, 3, 4], (4, [3, 1])),
                                                        ((0.2, 0.5, 0.6), (0.6, [0.5, 0.2]))])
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
def test_dose_map_info_of_apply_metadata_to_rt_dose(rt_dose_builder, dose_map, voxel_size, axis_z_y_x, convert_to_int,
                                                    expected_dose_grid, expected_voxel, scaling_factor):
    rt_dose_builder.add_dose_grid(dose_map, voxel_size, axis_z_y_x, convert_to_int)
    rt_dose_builder.build()

    assert np.array_equal(rt_dose_builder.rt_dose.pixel_array, expected_dose_grid)
    assert rt_dose_builder.rt_dose.SliceThickness == expected_voxel[0]
    assert rt_dose_builder.rt_dose.PixelSpacing == expected_voxel[1]
    assert rt_dose_builder.rt_dose.Rows == expected_dose_grid.shape[1]
    assert rt_dose_builder.rt_dose.Columns == expected_dose_grid.shape[2]
    assert rt_dose_builder.rt_dose.NumberOfFrames == expected_dose_grid.shape[0]
    assert rt_dose_builder.rt_dose.pixel_array.dtype == expected_dose_grid.dtype
    assert rt_dose_builder.rt_dose.DoseGridScaling == scaling_factor


def test_generate_offset_vector():
    pass


@pytest.mark.parametrize('rt_dose_builder, expected',
                         [((16,), None)], indirect=["rt_dose_builder"])
def test_get_rt_dose_(rt_dose_builder, expected):
    assert rt_dose_builder.rt_dose == expected
    rt_dose_builder.build()
    assert rt_dose_builder.rt_dose == expected
    rt_dose_builder.add_dose_grid(np.ones((10, 10, 10)), [1, 2, 3])
    rt_dose_builder.build()
    assert rt_dose_builder.rt_dose != expected


@pytest.fixture
def saving_path(request):
    path_tmp = os.path.join(TEST_ROOT, "test_data", "tmp", request.param)
    yield path_tmp
    if os.path.exists(path_tmp):
        os.remove(path_tmp)


@pytest.mark.parametrize('rt_dose_builder',
                         [(32, 2.0),
                          (32, 2.0, "BEAM"),
                          (32, 2.0, "BEAM", "ERROR"),
                          (32, 2.0, "BEAM", "ERROR", "RELATIVE"),
                          (32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0]),
                          (32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0], [50, 50, 50]),
                          (32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0], [50, 50, 50], "Comment"),
                          (32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0], [50, 50, 50], "Comment",
                           "['P', 'F']"),
                          (32, 2.0, "BEAM", "ERROR", "RELATIVE", [0, 0, 1, 0, 1, 0], [50, 50, 50], "Comment",
                           "['P', 'F']", "Python")],
                         indirect=True)
@pytest.mark.parametrize('voxel_size, expected_voxel', [([0.2, 0.5, 0.6], (0.6, [0.5, 0.2])),
                                                        ([1, 3, 4], (4, [3, 1])),
                                                        ((0.2, 0.5, 0.6), (0.6, [0.5, 0.2]))])
@pytest.mark.parametrize('dose_map, axis_z_y_x, convert_to_int, expected_dose_grid, scaling_factor',
                         [(((40, 45, 50), 100, np.int16), True, False,
                           (100 * np.ones((40, 45, 50))).astype(dtype=np.uint32), 2.0),
                          (((40, 45, 50), 100, np.int16), True, False,
                           (100 * np.ones((40, 45, 50))).astype(dtype=np.uint32), 2.0),
                          (((50, 45, 40), 1000, np.int16), False, False,
                           (1000 * np.ones((40, 45, 50))).astype(dtype=np.uint32), 2.0),
                          (((50, 45, 40), 0.0001, np.float32), False, True,
                           (np.ones((40, 45, 50))).astype(dtype=np.uint32), 0.0002)
                          ],
                         indirect=["dose_map"])
@pytest.mark.parametrize('saving_path', ["dicom.dcm", "rt_dose1.dcm", "THE_FILE.dcm"], indirect=True)
def test_save_rt_dose_to(rt_dose_builder, dose_map, voxel_size, axis_z_y_x, convert_to_int,
                         expected_dose_grid, expected_voxel, scaling_factor, saving_path):
    rt_dose_builder.add_dose_grid(dose_map, voxel_size, axis_z_y_x, convert_to_int)
    rt_dose_builder.build()
    assert not os.path.exists(saving_path)
    rt_dose_builder.save_rt_dose_to(saving_path)
    assert os.path.exists(saving_path)

    saved_rt_dose = pydicom.dcmread(saving_path)
    assert np.array_equal(rt_dose_builder.rt_dose.pixel_array, expected_dose_grid)
    assert float(saved_rt_dose.SliceThickness) == expected_voxel[0]
    assert saved_rt_dose.PixelSpacing == expected_voxel[1]
    assert saved_rt_dose.Rows == expected_dose_grid.shape[1]
    assert saved_rt_dose.Columns == expected_dose_grid.shape[2]
    assert saved_rt_dose.NumberOfFrames == expected_dose_grid.shape[0]
    assert saved_rt_dose.pixel_array.dtype == expected_dose_grid.dtype
    assert float(saved_rt_dose.DoseGridScaling) == scaling_factor
