from django import forms

from booking_portal.models.instrument.requests import ImpedanceAnalyzer

from .base import UserDetailsForm, UserRemarkForm


class ImpedanceAnalyzerForm(UserDetailsForm, UserRemarkForm):
    title = "Solartron 1260 Impedance / Gain-Phase Analyzer"
    subtitle = "Solartron 1260 Impedance / Gain-Phase Analyzer"
    help_text = """
    Note: Discuss measurement requirements with the technical operator before analysis. Do not change instrument connections or settings without prior approval. Inform technical staff before and after measurements.
    <br><b>Please provide any other important information in other remarks (e.g. toxic samples)</b>
    """

    class Meta(UserDetailsForm.Meta, UserRemarkForm.Meta):
        model = ImpedanceAnalyzer
        fields = (
            UserDetailsForm.Meta.fields
            + (
                "sample_code",
                "sample_type",
                "measurement_required",
                "frequency_range_start",
                "frequency_range_end",
                "excitation_voltage",
                "dc_bias",
                "sample_area",
                "sample_thickness",
                "impedance_range_start",
                "impedance_range_end",
            )
            + UserRemarkForm.Meta.fields
        )

        labels = dict(
            **UserDetailsForm.Meta.labels,
            **UserRemarkForm.Meta.labels,
            sample_code="Sample Code",
            sample_type="Sample Type / Material",
            measurement_required="Measurement Required",
            frequency_range_start="Frequency Range Start (Hz)",
            frequency_range_end="Frequency Range End (Hz)",
            excitation_voltage="Excitation Voltage (V)",
            dc_bias="DC Bias (V, if required)",
            sample_area="Sample Area (mm², required for permittivity)",
            sample_thickness="Sample Thickness (mm, required for permittivity)",
            impedance_range_start="Expected Impedance Range Start (Ω)",
            impedance_range_end="Expected Impedance Range End (Ω)",
        )

        widgets = dict(
            **UserDetailsForm.Meta.widgets,
            **UserRemarkForm.Meta.widgets,
            sample_code=forms.TextInput(
                attrs={
                    "class": "form-control",
                }
            ),
            sample_type=forms.TextInput(
                attrs={
                    "class": "form-control",
                }
            ),
            measurement_required=forms.Select(
                attrs={
                    "class": "form-control",
                }
            ),
            frequency_range_start=forms.NumberInput(
                attrs={
                    "class": "form-control",
                }
            ),
            frequency_range_end=forms.NumberInput(
                attrs={
                    "class": "form-control",
                }
            ),
            excitation_voltage=forms.NumberInput(
                attrs={
                    "class": "form-control",
                }
            ),
            dc_bias=forms.NumberInput(
                attrs={
                    "class": "form-control",
                }
            ),
            sample_area=forms.NumberInput(
                attrs={
                    "class": "form-control",
                }
            ),
            sample_thickness=forms.NumberInput(
                attrs={
                    "class": "form-control",
                }
            ),
            impedance_range_start=forms.NumberInput(
                attrs={
                    "class": "form-control",
                }
            ),
            impedance_range_end=forms.NumberInput(
                attrs={
                    "class": "form-control",
                }
            ),
        )
