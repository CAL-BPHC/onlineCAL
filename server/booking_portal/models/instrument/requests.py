from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.forms import ValidationError

from ..slot import date_label


class UserDetail(models.Model):
    # user_name = models.ForeignKey("Student", on_delete=models.CASCADE)
    user_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True)
    user_id = models.PositiveIntegerField(null=True)
    user_name = GenericForeignKey("user_type", "user_id")

    phone_number = models.CharField(max_length=10)
    date = models.DateField()
    time = models.TimeField()
    duration = models.CharField(max_length=75)
    sup_name = models.ForeignKey("Faculty", on_delete=models.CASCADE, null=True)
    sup_dept = models.CharField(max_length=75, null=True)
    number_of_samples = models.IntegerField(validators=[MinValueValidator(1)])
    sample_from_outside = models.CharField(
        max_length=3, choices=[("Yes", "Yes"), ("No", "No")]
    )
    origin_of_sample = models.CharField(max_length=75)
    req_discussed = models.CharField(
        max_length=3, choices=[("Yes", "Yes"), ("No", "No")]
    )

    def __str__(self):
        # _meta names the concrete instrument model ("FESEM"), or "User Detail"
        # for rows read through the base model's own admin, where the time is
        # what tells same-day rows apart.
        return f"{self._meta.verbose_name} : {date_label(self.date)} - {self.time}"

    class Meta:
        verbose_name = "User Detail"
        verbose_name_plural = "User Details"


class UserRemark(models.Model):
    userremark_id = models.AutoField(primary_key=True)
    student_remarks = models.CharField(max_length=250, blank=True, null=True)
    faculty_remarks = models.CharField(max_length=250, blank=True, null=True)
    department_remarks = models.CharField(max_length=250, blank=True, null=True)
    lab_assistant_remarks = models.CharField(max_length=250, blank=True, null=True)

    class Meta:
        verbose_name = "User Remark"
        verbose_name_plural = "User Remarks"


class FESEM(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    sample_nature = models.CharField(
        max_length=15,
        choices=[
            ("Metal", "Metal"),
            ("Film", "Film"),
            ("Crystal", "Crystal"),
            ("Powder", "Powder"),
            ("Biological", "Biological"),
            ("Ceramic", "Ceramic"),
            ("Tissue", "Tissue"),
            ("Others", "Others"),
        ],
    )
    analysis_nature = models.CharField(max_length=75)
    sputter_required = models.CharField(
        max_length=3,
        choices=[
            ("Yes", "Yes"),
            ("No", "No"),
        ],
    )

    class Meta:
        verbose_name = "FESEM"
        verbose_name_plural = "FESEM"


class TCSPC(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    sample_nature = models.CharField(
        max_length=15,
        choices=[
            ("Metal", "Metal"),
            ("Film", "Film"),
            ("Crystal", "Crystal"),
            ("Powder", "Powder"),
            ("Biological", "Biological"),
            ("Ceramic", "Ceramic"),
            ("Tissue", "Tissue"),
            ("Others", "Others"),
        ],
    )
    chemical_composition = models.CharField(max_length=75)

    class Meta:
        verbose_name = "TCSPC"
        verbose_name_plural = "TCSPC"


class FTIR(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    composition = models.CharField(max_length=75)
    state = models.CharField(
        max_length=10,
        choices=[
            ("Solid", "Solid"),
            ("Liquid", "Liquid"),
        ],
    )
    solvent = models.CharField(max_length=75)

    class Meta:
        verbose_name = "FTIR"
        verbose_name_plural = "FTIR"


class LCMS(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    composition = models.CharField(max_length=75)
    phase = models.CharField(max_length=75)
    no_of_lc_peaks = models.IntegerField()
    solvent_solubility = models.CharField(max_length=75)
    exact_mass = models.CharField(max_length=75)
    mass_adducts = models.CharField(max_length=75)
    analysis_mode = models.CharField(
        max_length=10,
        choices=[
            ("Positive", "Positive"),
            ("Negative", "Negative"),
        ],
    )

    class Meta:
        verbose_name = "LCMS"
        verbose_name_plural = "LCMS"


class Rheometer(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    ingredient_details = models.CharField(max_length=75)
    physical_characteristics = models.CharField(max_length=75)
    chemical_nature = models.CharField(max_length=75)
    origin = models.CharField(
        max_length=10, choices=[("Natural", "Natural"), ("Synthetic", "Synthetic")]
    )
    analysis_required = models.CharField(max_length=75)

    class Meta:
        verbose_name = "Rheometer"
        verbose_name_plural = "Rheometer"


class AAS(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    elements = models.CharField(max_length=75)

    class Meta:
        verbose_name = "AAS"
        verbose_name_plural = "AAS"


class TGA(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    chemical_composition = models.CharField(max_length=75)
    sample_amount = models.CharField(max_length=75)
    heating_program = models.CharField(
        max_length=15,
        choices=[
            ("Dynamic", "Dynamic"),
            ("Isothermal", "Isothermal"),
        ],
    )
    temperature = models.CharField(max_length=75)
    atmosphere = models.CharField(
        max_length=5,
        choices=[
            ("N2", "N2"),
            ("Ar", "Ar"),
            ("Air", "Air"),
        ],
    )
    heating_rate = models.CharField(max_length=75)
    sample_solubility = models.CharField(max_length=75)

    class Meta:
        verbose_name = "TGA"
        verbose_name_plural = "TGA"


class BET(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    pretreatment_conditions = models.CharField(max_length=75)
    precautions = models.CharField(max_length=75)
    adsorption = models.CharField(max_length=75)
    surface_area = models.CharField(max_length=75)

    class Meta:
        verbose_name = "BET"
        verbose_name_plural = "BET"


class CDSpectrophotometer(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    wavelength_scan_start = models.CharField(max_length=75)
    wavelength_scan_end = models.CharField(max_length=75)
    wavelength_fixed = models.CharField(max_length=75)
    temp_range_scan_start = models.CharField(max_length=75)
    temp_range_scan_end = models.CharField(max_length=75)
    temp_range_fixed = models.CharField(max_length=75)
    concentration = models.CharField(max_length=75)
    cell_path_length = models.CharField(max_length=75)

    class Meta:
        verbose_name = "CDSpectrophotometer"
        verbose_name_plural = "CDSpectrophotometer"


class LSCM(UserDetail, UserRemark):
    sample_description = models.CharField(max_length=75)
    dye = models.CharField(max_length=75)
    excitation_wavelength = models.CharField(max_length=75)
    emission_range = models.CharField(max_length=75)
    analysis_details = models.CharField(max_length=75)

    class Meta:
        verbose_name = "LSCM"
        verbose_name_plural = "LSCM"


class DSC(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    chemical_composition = models.CharField(max_length=75)
    sample_amount = models.CharField(max_length=75)
    heating_program = models.CharField(
        max_length=15, choices=[("Dynamic", "Dynamic"), ("Isothermal", "Isothermal")]
    )
    temp_range = models.CharField(max_length=75)
    atmosphere = models.CharField(
        max_length=5,
        choices=[
            ("N2", "N2"),
            ("Ar", "Ar"),
            ("Air", "Air"),
        ],
    )
    heating_rate = models.CharField(max_length=75)

    class Meta:
        verbose_name = "DSC"
        verbose_name_plural = "DSC"


class GC(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    appearance = models.CharField(max_length=75)
    no_of_gc_peaks = models.IntegerField()
    solvent_solubility = models.CharField(max_length=75)
    column_details = models.CharField(max_length=75)
    exp_mol_wt = models.CharField(max_length=75)
    mp_bp = models.CharField(max_length=75)
    sample_source = models.CharField(
        max_length=15,
        choices=[
            ("Natural", "Natural"),
            ("Synthesis", "Synthesis"),
            ("Waste", "Waste"),
        ],
    )

    class Meta:
        verbose_name = "GC"
        verbose_name_plural = "GC"


class EDXRF(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    sample_nature = models.CharField(
        max_length=15,
        choices=[
            ("Powder", "Powder"),
            ("Metal", "Metal"),
            ("Film", "Film"),
            ("Biological", "Biological"),
            ("Concrete", "Concrete"),
        ],
    )
    elements_present = models.CharField(max_length=75)

    class Meta:
        verbose_name = "EDXRF"
        verbose_name_plural = "EDXRF"


class HLPCBase(models.Model):
    """Abstract base model for HLPC type instruments

    HLPC-type instruments (HLPC and HLPC-FD) uses the
    same form. This abstract model provides the common
    fields.
    """

    sample_code = models.CharField(max_length=75)
    sample_information = models.CharField(max_length=75)
    mobile_phase = models.CharField(max_length=75)
    column_for_lc = models.CharField(max_length=75)
    detection_wavelength = models.CharField(max_length=75)

    class Meta:
        abstract = True


class HPLC(UserDetail, UserRemark, HLPCBase):
    class Meta:
        verbose_name = "HPLC"
        verbose_name_plural = "HPLC"


class HPLC_FD(UserDetail, UserRemark, HLPCBase):
    class Meta:
        verbose_name = "HPLC-FD"
        verbose_name_plural = "HPLC-FD"


class NMR(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    sample_nature = models.CharField(
        max_length=10,
        choices=[
            ("Solid", "Solid"),
            ("Liquid", "Liquid"),
        ],
    )
    quantity = models.CharField(max_length=75)
    solvent = models.CharField(max_length=75)
    analysis = models.CharField(max_length=75)
    experiment = models.CharField(max_length=75)
    spectral_range = models.CharField(max_length=75)

    class Meta:
        verbose_name = "NMR"
        verbose_name_plural = "NMR"


class PXRD(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    chemical_composition = models.CharField(max_length=75)
    sample_description = models.CharField(
        max_length=10,
        choices=[
            ("Film", "Film"),
            ("Powder", "Powder"),
            ("Pellet", "Pellet"),
        ],
    )
    range = models.CharField(max_length=75)
    scanning_rate = models.CharField(max_length=75)

    class Meta:
        verbose_name = "PXRD"
        verbose_name_plural = "PXRD"


class SAXS_WAXS(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    nature_of_samples = models.CharField(
        max_length=10,
        choices=[
            ("Film", "Film"),
            ("Liquid", "Liquid"),
            ("Powder", "Powder"),
            ("Other", "Other"),
        ],
    )

    class Meta:
        verbose_name = "SAXS/WAXS"
        verbose_name_plural = "SAXS/WAXS"


class SCXRD(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    chemical_composition = models.CharField(max_length=75)
    scanning_rate = models.CharField(max_length=75)
    source = models.CharField(
        max_length=5,
        choices=[
            ("Cu", "Cu"),
            ("Mo", "Mo"),
        ],
    )

    class Meta:
        verbose_name = "SCXRD"
        verbose_name_plural = "SCXRD"


class XPS(UserDetail, UserRemark):
    sample_name = models.CharField(max_length=75)
    sample_nature = models.CharField(max_length=75)
    chemical_composition = models.CharField(max_length=75)
    sample_property = models.CharField(
        max_length=20,
        choices=[
            ("Conducting", "Conducting"),
            ("Semi Conducting", "Semi Conducting"),
            ("Insulating", "Insulating"),
        ],
    )
    analysed_elements = models.CharField(max_length=75)
    scan_details = models.CharField(max_length=75)

    class Meta:
        verbose_name = "XPS"
        verbose_name_plural = "XPS"


class UVSpectrophotometer(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    sample_composition = models.CharField(max_length=75)
    molecular_weight = models.CharField(max_length=75)
    analysis_mode = models.CharField(
        max_length=10,
        choices=[
            ("Solid", "Solid"),
            ("Liquid", "Liquid"),
            ("Thin Film", "Thin Film"),
        ],
    )
    wavelength = models.CharField(max_length=75)
    ordinate_mode = models.CharField(max_length=75)

    class Meta:
        verbose_name = "UVSpectrophotometer"
        verbose_name_plural = "UVSpectrophotometer"


class UTM(UserDetail, UserRemark):
    TEST_TYPE_TENSILE = "tensile"
    TEST_TYPE_COMPRESSION = "compression"
    TEST_TYPE_3POINT_BENDING = "3-point-bending"
    TEST_TYPE_ILSS = "ilss"
    TEST_TYPE_DOUBLE_CANT_BEAM = "double-cant-beam"

    TEST_TYPE_CHOICES = (
        (TEST_TYPE_TENSILE, "Tensile"),
        (TEST_TYPE_COMPRESSION, "Compression"),
        (TEST_TYPE_3POINT_BENDING, "3 Point Bending"),
        (TEST_TYPE_ILSS, "ILSS"),
        (TEST_TYPE_DOUBLE_CANT_BEAM, "Double Cantilever Beam"),
    )

    material = models.CharField(max_length=75)
    test_type = models.CharField(max_length=75, choices=TEST_TYPE_CHOICES)
    test_speed = models.DecimalField(
        max_digits=9,
        decimal_places=4,
        help_text=("<small>Precision upto 4 decimal places</small>"),
    )
    temperature = models.IntegerField(
        help_text=(
            "<small>"
            "The temperature ranges are as follows:</br>"
            "Room Temperature = 25°C</br>"
            "Temperature Chamber = -70°C - 250°C</br>"
            "Furnace = 250°C - 1200°C</br>"
            "Any additional remarks can be specified in the box below.</br>"
            "</small>"
        )
    )

    class Meta:
        verbose_name = "UTM"
        verbose_name_plural = "UTM"


class VSM(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    sample_nature = models.CharField(
        max_length=10,
        choices=[
            ("Powder", "Powder"),
            ("Pellet", "Pellet"),
            ("Liquid", "Liquid"),
        ],
    )
    field = models.CharField(max_length=75)
    step_size = models.CharField(max_length=75)

    class Meta:
        verbose_name = "VSM"
        verbose_name_plural = "VSM"


class EPR_ESR(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    sample_nature = models.CharField(
        max_length=10,
        choices=[
            ("Liquid", "Liquid"),
            ("Powder", "Powder"),
        ],
    )
    field = models.CharField(max_length=75)
    temperature_series = models.CharField(max_length=75)

    class Meta:
        verbose_name = "EPR/ESR"
        verbose_name_plural = "EPR/ESR"


class GPC(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    solvent_column = models.CharField(max_length=100)
    parameters = models.CharField(max_length=100)

    class Meta:
        verbose_name = "GPC"
        verbose_name_plural = "GPC"


class CHNS(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    sample_nature = models.CharField(
        max_length=10,
        choices=[
            ("Liquid", "Liquid"),
            ("Powder", "Powder"),
        ],
    )
    parameters = models.CharField(max_length=100)

    class Meta:
        verbose_name = "CHNS"
        verbose_name_plural = "CHNS"


class RT_PCR(UserDetail, UserRemark):
    sample_type = models.CharField(max_length=75)
    slot_duration = models.CharField(max_length=75)
    fluorophore = models.CharField(max_length=75)
    strips_plate = models.CharField(max_length=75)

    class Meta:
        verbose_name = "RT-PCR"
        verbose_name_plural = "RT-PCR"


class Quantachrome(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    pretreatment_conditions = models.CharField(max_length=200)
    precautions = models.CharField(max_length=200)
    adsorption = models.CharField(max_length=75)
    surface_area_pore_size = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Quantachrome"
        verbose_name_plural = "Quantachrome"


class DLS(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    slot_duration = models.CharField(max_length=75)
    cuvettes = models.CharField(
        max_length=10,
        choices=[
            ("Disposable", "Disposable"),
            ("Glass", "Glass"),
            ("Quartz", "Quartz"),
            ("Omega", "Omega"),
            ("Univette", "Univette"),
        ],
    )
    solvent = models.CharField(max_length=75)
    additional_info = models.CharField(max_length=300)

    class Meta:
        verbose_name = "DLS-700"
        verbose_name_plural = "DLS-700"


class BDFACS(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    slot_duration = models.CharField(max_length=75)
    lasers = models.CharField(max_length=75)
    excitation_emission = models.CharField(max_length=75)
    analysis_cell_sorting = models.CharField(max_length=75)
    additional_info = models.CharField(max_length=300)

    class Meta:
        verbose_name = "BD-FACS"
        verbose_name_plural = "BD-FACS"


class ContactAngle(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    slot_duration = models.CharField(max_length=75)
    temperature = models.CharField(max_length=75)
    parameters = models.CharField(max_length=75)
    analysis_type = models.CharField(max_length=75)
    additional_info = models.CharField(max_length=300)

    class Meta:
        verbose_name = "Contact Angle"
        verbose_name_plural = "Contact Angle"


class DigitalPolarimeter(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    slot_duration = models.CharField(max_length=75)
    filters_used = models.CharField(max_length=75)
    measurement_type = models.CharField(max_length=75)
    solvent = models.CharField(max_length=75)
    cuvette_path_length = models.CharField(max_length=300)
    additional_info = models.CharField(max_length=300)

    class Meta:
        verbose_name = "Digital Polarimeter"
        verbose_name_plural = "Digital Polarimeter"


class Fluorolog3(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    slot_duration = models.CharField(max_length=75)
    solvent = models.CharField(max_length=75)
    excitation_emission = models.CharField(max_length=75)
    sample_type = models.CharField(max_length=75)
    utilization_of_source = models.CharField(max_length=300)
    additional_info = models.CharField(max_length=300)

    class Meta:
        verbose_name = "Fluorolog3"
        verbose_name_plural = "Fluorolog3"


class Fluoromax(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    slot_duration = models.CharField(max_length=75)
    lasers = models.CharField(max_length=75)
    excitation_emission = models.CharField(max_length=75)
    sample_type = models.CharField(max_length=75)
    utilization_of_source = models.CharField(max_length=300)
    additional_info = models.CharField(max_length=300)

    class Meta:
        verbose_name = "Fluoromax"
        verbose_name_plural = "Fluoromax"


class SpectraFluorimeter(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    slot_duration = models.CharField(max_length=75)
    solvent = models.CharField(max_length=75)
    excitation_emission = models.CharField(max_length=75)
    sample_type = models.CharField(max_length=75)
    utilization_of_source = models.CharField(max_length=300)
    additional_info = models.CharField(max_length=300)

    class Meta:
        verbose_name = "Spectra Fluorimeter"
        verbose_name_plural = "Spectra Fluorimeter"


class Ultracentrifuge(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    slot_duration = models.CharField(max_length=75)
    rotor_used = models.CharField(
        max_length=25,
        choices=[
            ("SW-41-Ti", "SW-41-Ti"),
            ("70-Ti", "70-Ti"),
            ("100-Ti", "100-Ti"),
        ],
    )
    solvent = models.CharField(max_length=75)
    tubes_used = models.CharField(max_length=75)
    utilization_of_rotor = models.CharField(max_length=300)
    additional_info = models.CharField(max_length=300)

    class Meta:
        verbose_name = "Ultracentrifuge"
        verbose_name_plural = "Ultracentrifuge"


class FreezeDryer(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    solvent = models.CharField(max_length=75)
    freezing_point = models.CharField(max_length=75)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = "Freeze Dryer"
        verbose_name_plural = "Freeze Dryer"


class TubularMuffleFurnace(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    sample_nature = models.CharField(
        max_length=10,
        choices=[
            ("Powder", "Powder"),
            ("Film", "Film"),
        ],
    )
    temperature = models.IntegerField()
    quantity = models.IntegerField(validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = "Tubular/Muffle Furnace"
        verbose_name_plural = "Tubular/Muffle Furnace"


class AFM(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    sample_nature = models.CharField(
        max_length=10,
        choices=[
            ("Film", "Film"),
        ],
    )
    imaging_mode = models.CharField(
        max_length=50,
        choices=[
            ("Static Force", "Static Force"),
            ("Dynamic Force", "Dynamic Force"),
            ("Phase Contrast", "Phase Contrast"),
            ("Lateral Force", "Lateral Force"),
            ("Standard Spectroscopy", "Standard Spectroscopy"),
            ("Force Modulation", "Force Modulation"),
            ("Standard Lithography", "Standard Lithography"),
            ("Standard Conductive AFM", "Standard Conductive AFM"),
            ("EFM", "EFM"),
            ("MFM", "MFM"),
            ("Liquid Cell Imaging", "Liquid Cell Imaging"),
        ],
    )

    class Meta:
        verbose_name = "AFM"
        verbose_name_plural = "AFM"


class ICPMS(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    sample_state = models.CharField(max_length=75)
    target_elements_concentration = models.IntegerField(
        validators=[MaxValueValidator(200), MinValueValidator(1)]
    )

    class Meta:
        verbose_name = "ICP-MS"
        verbose_name_plural = "ICP-MS"


class ConfocalRamanSpectrometer(UserDetail, UserRemark):
    sample_code = models.CharField(max_length=75)
    sample_nature = models.CharField(
        max_length=10,
        choices=[
            ("Powder", "Powder"),
            ("Film", "Film"),
        ],
    )
    scan_range_start = models.IntegerField()
    scan_range_end = models.IntegerField()
    wavelength = models.IntegerField()

    # validate that scan_range_end is greater than scan_range_start
    def clean(self):
        # A blank scan range is already a "this field is required" error on the
        # form; comparing the two Nones here would crash before it is shown.
        if self.scan_range_start is None or self.scan_range_end is None:
            return
        if self.scan_range_end <= self.scan_range_start:
            raise ValidationError(
                {
                    "scan_range_end": "Scan range end must be greater than scan range start."
                }
            )

    class Meta:
        verbose_name = "Confocal Raman Spectrometer"
        verbose_name_plural = "Confocal Raman Spectrometer"


class DSCTGA(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    temp_range_start = models.IntegerField()
    temp_range_end = models.IntegerField()
    atmosphere = models.CharField(
        max_length=5,
        choices=[
            ("N2", "N2"),
            ("Air", "Air"),
        ],
    )
    heating_rate = models.IntegerField(validators=[MinValueValidator(1)])

    def clean(self):
        if self.temp_range_start is None or self.temp_range_end is None:
            return
        if self.temp_range_end <= self.temp_range_start:
            raise ValidationError(
                {
                    "temp_range_end": "Temperature range end must be greater than temperature range start."
                }
            )

    class Meta:
        verbose_name = "DSC-TGA"
        verbose_name_plural = "DSC-TGA"


class FluorescenceMicroscope(UserDetail, UserRemark):
    sample_description = models.CharField(max_length=75)
    sample_type = models.CharField(max_length=75)
    imaging_mode = models.CharField(
        max_length=30,
        choices=[
            ("Fluorescence - Single Colour", "Fluorescence - Single Colour"),
            ("Fluorescence - Multi Colour", "Fluorescence - Multi Colour"),
            ("Brightfield", "Brightfield"),
            ("Black & White", "Black & White"),
        ],
    )

    class Meta:
        verbose_name = "Fluorescence Microscope"
        verbose_name_plural = "Fluorescence Microscope"


class NanoDrop(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    sample_type = models.CharField(max_length=75)
    analysis_required = models.CharField(
        max_length=15,
        choices=[
            ("Concentration", "Concentration"),
            ("Purity", "Purity"),
            ("Other", "Other"),
        ],
    )

    class Meta:
        verbose_name = "NanoDrop"
        verbose_name_plural = "NanoDrop"


class DLSZetasizer(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    cuvettes = models.CharField(
        max_length=10,
        choices=[
            ("Disposable", "Disposable"),
            ("Glass", "Glass"),
            ("Quartz", "Quartz"),
            ("Omega", "Omega"),
            ("Univette", "Univette"),
        ],
    )
    solvent = models.CharField(max_length=75)

    class Meta:
        verbose_name = "DLS Zetasizer"
        verbose_name_plural = "DLS Zetasizer"


class TGASetline(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    temp_range_start = models.IntegerField()
    temp_range_end = models.IntegerField()
    atmosphere = models.CharField(
        max_length=5,
        choices=[
            ("N2", "N2"),
            ("Air", "Air"),
        ],
    )
    heating_rate = models.IntegerField(validators=[MinValueValidator(1)])

    def clean(self):
        if self.temp_range_start is None or self.temp_range_end is None:
            return
        if self.temp_range_end <= self.temp_range_start:
            raise ValidationError(
                {
                    "temp_range_end": "Temperature range end must be greater than temperature range start."
                }
            )

    class Meta:
        verbose_name = "TGA Setline"
        verbose_name_plural = "TGA Setline"


class SpectraMax(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    plate_type = models.CharField(
        max_length=10,
        choices=[
            ("96-well", "96-well"),
            ("384-well", "384-well"),
            ("Other", "Other"),
        ],
    )
    read_mode = models.CharField(
        max_length=10,
        choices=[
            ("ABS", "ABS"),
            ("FRET", "FRET"),
            ("LUM", "LUM"),
            ("TRF", "TRF"),
            ("TR-FRET", "TR-FRET"),
            ("FP", "FP"),
            ("LUM-DUAL", "LUM-DUAL"),
        ],
    )
    read_type = models.CharField(
        max_length=10,
        choices=[
            ("Endpoint", "Endpoint"),
            ("Kinetic", "Kinetic"),
            ("Well Scan", "Well Scan"),
            ("Spectrum", "Spectrum"),
        ],
    )

    class Meta:
        verbose_name = "SpectraMax iD5"
        verbose_name_plural = "SpectraMax iD5"


class GCMS(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    required_gas = models.CharField(max_length=75)
    required_column = models.CharField(max_length=75)
    mol_wt_formula = models.CharField(max_length=75)
    required_detector = models.CharField(max_length=75)

    class Meta:
        verbose_name = "GC-MS"
        verbose_name_plural = "GC-MS"


class HighPressureFlowReactor(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    cuvettes = models.CharField(
        max_length=10,
        choices=[
            ("Disposable", "Disposable"),
            ("Glass", "Glass"),
            ("Quartz", "Quartz"),
            ("Omega", "Omega"),
            ("Univette", "Univette"),
        ],
    )
    solvent = models.CharField(max_length=75)

    class Meta:
        verbose_name = "High Pressure Flow Reactor"
        verbose_name_plural = "High Pressure Flow Reactor"


class HighPressureBatchReactor(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    cuvettes = models.CharField(
        max_length=10,
        choices=[
            ("Disposable", "Disposable"),
            ("Glass", "Glass"),
            ("Quartz", "Quartz"),
            ("Omega", "Omega"),
            ("Univette", "Univette"),
        ],
    )
    solvent = models.CharField(max_length=75)

    class Meta:
        verbose_name = "High Pressure Batch Reactor"
        verbose_name_plural = "High Pressure Batch Reactor"


class HighPressureGasAdsorption(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    sample_type = models.CharField(max_length=75)
    activation_temperature = models.IntegerField()
    activation_time = models.IntegerField(validators=[MinValueValidator(1)])
    required_gas = models.CharField(
        max_length=5,
        choices=[
            ("CH4", "CH4"),
            ("H2", "H2"),
            ("N2", "N2"),
            ("CO2", "CO2"),
        ],
    )
    temperature = models.IntegerField()
    pressure_range_start = models.FloatField(validators=[MinValueValidator(0)])
    pressure_range_end = models.FloatField()

    def clean(self):
        if self.pressure_range_start is None or self.pressure_range_end is None:
            return
        if self.pressure_range_end <= self.pressure_range_start:
            raise ValidationError(
                {
                    "pressure_range_end": "Pressure range end must be greater than pressure range start."
                }
            )

    class Meta:
        verbose_name = "High Pressure Gas Adsorption Instrument"
        verbose_name_plural = "High Pressure Gas Adsorption Instrument"


class BatteryFabricationTesting(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    cuvettes = models.CharField(
        max_length=10,
        choices=[
            ("Disposable", "Disposable"),
            ("Glass", "Glass"),
            ("Quartz", "Quartz"),
            ("Omega", "Omega"),
            ("Univette", "Univette"),
        ],
    )
    solvent = models.CharField(max_length=75)

    class Meta:
        verbose_name = "Battery Fabrication and Testing Unit"
        verbose_name_plural = "Battery Fabrication and Testing Unit"


class SolarSimulator(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    measurement_requirement = models.CharField(max_length=75)
    measurement_condition = models.CharField(max_length=75)
    light_intensity = models.IntegerField(validators=[MinValueValidator(1)])

    class Meta:
        verbose_name = "Solar Simulator"
        verbose_name_plural = "Solar Simulator"


class KeithleySourceMeter(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    iv_characterization = models.CharField(
        max_length=3,
        choices=[
            ("Yes", "Yes"),
            ("No", "No"),
        ],
    )
    resistance_measurement = models.CharField(
        max_length=3,
        choices=[
            ("Yes", "Yes"),
            ("No", "No"),
        ],
    )
    voltage_range_start = models.FloatField()
    voltage_range_end = models.FloatField()
    current_range_start = models.FloatField()
    current_range_end = models.FloatField()

    def clean(self):
        errors = {}
        if self.iv_characterization == "No" and self.resistance_measurement == "No":
            errors["iv_characterization"] = (
                "Choose at least one of I–V characterization and resistance measurement."
            )
        # A start equal to the end is a single fixed value, such as one bias
        # voltage or one current limit.
        if (
            self.voltage_range_start is not None
            and self.voltage_range_end is not None
            and self.voltage_range_end < self.voltage_range_start
        ):
            errors["voltage_range_end"] = (
                "Voltage range end cannot be less than voltage range start."
            )
        if (
            self.current_range_start is not None
            and self.current_range_end is not None
            and self.current_range_end < self.current_range_start
        ):
            errors["current_range_end"] = (
                "Current range end cannot be less than current range start."
            )
        if errors:
            raise ValidationError(errors)

    class Meta:
        verbose_name = "Keithley Source Meter"
        verbose_name_plural = "Keithley Source Meter"


class InSituFTIR(UserDetail, UserRemark):
    sample_codes = models.CharField(max_length=75)
    composition = models.CharField(max_length=75)
    state = models.CharField(
        max_length=10,
        choices=[
            ("Solid", "Solid"),
            ("Liquid", "Liquid"),
        ],
    )
    solvent = models.CharField(max_length=75, blank=True)

    class Meta:
        verbose_name = "In-situ FTIR"
        verbose_name_plural = "In-situ FTIR"


class Glovebox(UserDetail, UserRemark):
    sample_type = models.CharField(max_length=75)
    experiment_type = models.CharField(max_length=250)

    class Meta:
        verbose_name = "Glovebox"
        verbose_name_plural = "Glovebox"


class ImpedanceAnalyzer(UserDetail, UserRemark):
    PERMITTIVITY = "Permittivity"

    sample_code = models.CharField(max_length=75)
    sample_type = models.CharField(max_length=75)
    measurement_required = models.CharField(
        max_length=25,
        choices=[
            ("Impedance Magnitude (Z)", "Impedance Magnitude (Z)"),
            ("Phase (θ)", "Phase (θ)"),
            (PERMITTIVITY, PERMITTIVITY),
        ],
    )
    frequency_range_start = models.FloatField(validators=[MinValueValidator(0)])
    frequency_range_end = models.FloatField()
    excitation_voltage = models.FloatField(validators=[MinValueValidator(0)])
    dc_bias = models.FloatField(null=True, blank=True)
    sample_area = models.FloatField(
        null=True, blank=True, validators=[MinValueValidator(0)]
    )
    sample_thickness = models.FloatField(
        null=True, blank=True, validators=[MinValueValidator(0)]
    )
    impedance_range_start = models.FloatField(validators=[MinValueValidator(0)])
    impedance_range_end = models.FloatField()

    def clean(self):
        errors = {}
        # A start equal to the end is a single fixed value.
        if (
            self.frequency_range_start is not None
            and self.frequency_range_end is not None
            and self.frequency_range_end < self.frequency_range_start
        ):
            errors["frequency_range_end"] = (
                "Frequency range end cannot be less than frequency range start."
            )
        if (
            self.impedance_range_start is not None
            and self.impedance_range_end is not None
            and self.impedance_range_end < self.impedance_range_start
        ):
            errors["impedance_range_end"] = (
                "Impedance range end cannot be less than impedance range start."
            )
        if self.measurement_required == self.PERMITTIVITY:
            for field in ("sample_area", "sample_thickness"):
                if getattr(self, field) is None:
                    errors[field] = "Required for permittivity measurements."
        if errors:
            raise ValidationError(errors)

    class Meta:
        verbose_name = "Solartron 1260 Impedance / Gain-Phase Analyzer"
        verbose_name_plural = "Solartron 1260 Impedance / Gain-Phase Analyzer"
