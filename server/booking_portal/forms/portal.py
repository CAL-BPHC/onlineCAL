from crispy_forms.helper import FormHelper
from crispy_forms.layout import ButtonHolder, Layout, Submit
from django import forms
from django.db.models import Q
from django.urls import reverse
from django.utils.timezone import localdate

from ..models.instrument import Instrument
from ..models.slot import Slot
from ..models.user import Student


class SlotModelChoiceField(forms.ModelChoiceField):
    """Provides customized representation for
    Slot Field in ModelChoiceField"""

    def label_from_instance(self, obj):
        # Returns description property of Slot Model
        return obj.description


class InstrumentList(forms.Form):
    """Form for selecting instruments for booking"""

    instruments = forms.ModelChoiceField(queryset=Instrument.objects.all())

    def __init__(self, *args, student=None, **kwargs):
        super().__init__(*args, **kwargs)
        if student is not None:
            self.fields["instruments"].queryset = student.instruments.all()

        self.helper = FormHelper(self)
        self.helper.form_show_labels = False
        self.helper.form_action = reverse("slot-list")
        self.helper.layout = Layout(
            "instruments",
            ButtonHolder(
                Submit("proceed", value="Proceed", css_class="btn-primary btn-md")
            ),
        )


class StudentSearchForm(forms.Form):
    """Filters the students on the portal admin's instrument access page.

    Each filled-in field narrows the list further, like column filters in a
    spreadsheet.
    """

    student = forms.CharField(required=False)
    supervisor = forms.CharField(required=False)
    department = forms.CharField(required=False)
    instrument = forms.ModelMultipleChoiceField(
        queryset=Instrument.objects.all(),
        required=False,
        label="Can book any of",
        widget=forms.CheckboxSelectMultiple(attrs={"class": "mr-2"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            "student": "Names or emails, comma-separated",
            "supervisor": "Name or email",
            "department": "Name or email",
        }
        for name, placeholder in placeholders.items():
            self.fields[name].widget.attrs.update(
                {"class": "form-control", "placeholder": placeholder}
            )

    def clean_student(self):
        # several at once, so a group trained together can be ticked together
        terms = (term.strip() for term in self.cleaned_data["student"].split(","))
        return [term for term in terms if term]

    def describe(self):
        """The filled-in filters in words, e.g. "Department chem; Can book any of NMR" """
        described = []
        for name, value in self.cleaned_data.items():
            if name == "student":
                value = ", ".join(value)
            elif name == "instrument":
                value = (
                    ", ".join(instrument.name for instrument in value)
                    if len(value) <= 3
                    else f"{len(value)} instruments"
                )
            if value:
                described.append(f"{self[name].label} {value}")
        return "; ".join(described)

    def filter(self, students):
        """The students that match every filled-in filter"""
        data = self.cleaned_data
        if data["student"]:
            match = Q()
            for term in data["student"]:
                match |= Q(name__icontains=term) | Q(email__icontains=term)
            students = students.filter(match)
        for field, user in (
            ("supervisor", "supervisor"),
            ("department", "supervisor__department"),
        ):
            term = data[field]
            if term:
                students = students.filter(
                    Q(**{f"{user}__name__icontains": term})
                    | Q(**{f"{user}__email__icontains": term})
                )
        if data["instrument"]:
            # can book any of them
            students = students.filter(instruments__in=data["instrument"]).distinct()
        return students


class InstrumentAccessForm(forms.Form):
    """Assigns one instrument to a student, or revokes it"""

    ASSIGN = "assign"
    REVOKE = "revoke"

    instrument = forms.ModelChoiceField(queryset=Instrument.objects.all())
    action = forms.ChoiceField(choices=((ASSIGN, "Assign"), (REVOKE, "Revoke")))


class BulkInstrumentAccessForm(InstrumentAccessForm):
    """Assigns one instrument to several students at once, or revokes it.

    The students are the ticked ones, or every student matching the page's
    filters when `all_matching` is set.
    """

    students = forms.ModelMultipleChoiceField(
        queryset=Student.objects.all(), required=False
    )
    all_matching = forms.BooleanField(required=False)

    def clean(self):
        cleaned_data = super().clean()
        if not cleaned_data.get("students") and not cleaned_data.get("all_matching"):
            raise forms.ValidationError("Tick at least one student.")
        return cleaned_data


class SlotList(forms.Form):
    """Form for selecting an empty slot of a given
    instrument"""

    def __init__(self, instr, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["slots"] = SlotModelChoiceField(
            queryset=Slot.objects.filter(
                instrument=instr, status=Slot.STATUS_1, date__gte=localdate()
            )
        )

        self.helper = FormHelper(self)
        self.helper.form_show_labels = False
        self.helper.form_action = reverse("book-machine", kwargs={"instr_id": instr.pk})
        self.helper.form_method = "GET"
        self.helper.layout = Layout(
            "slots",
            ButtonHolder(
                Submit("proceed", value="Proceed", css_class="btn-primary btn-md")
            ),
        )
