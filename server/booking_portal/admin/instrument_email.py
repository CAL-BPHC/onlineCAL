from django import forms
from django.contrib import admin
from django.db.models import Count, Q
from django.template.loader import render_to_string

from booking_portal.mail import queue_bcc_emails
from booking_portal.models import Instrument, InstrumentEmail
from booking_portal.models.email import EmailModel

# Test users are skipped, as for announcements
TEST_USER_EMAIL_SUFFIX = "@email.com"


def recipients_of(instrument):
    """Emails of the active students who can book the instrument."""
    return list(
        instrument.students.filter(is_active=True)
        .exclude(email__endswith=TEST_USER_EMAIL_SUFFIX)
        .order_by("email")
        .values_list("email", flat=True)
    )


def queue_instrument_emails(instrument_email):
    """Queue the email for its instrument's students; returns how many it reaches."""
    recipients = recipients_of(instrument_email.instrument)
    context = {
        "message": instrument_email.text,
        "instrument": instrument_email.instrument,
    }
    queue_bcc_emails(
        recipients,
        subject=instrument_email.subject,
        text=render_to_string("email/instrument_email.txt", context),
        text_html=render_to_string("email/instrument_email.html", context),
        email_type=EmailModel.INSTRUMENT_EMAIL,
    )
    return len(recipients)


class InstrumentEmailForm(forms.ModelForm):
    class Meta:
        model = InstrumentEmail
        fields = ("instrument", "subject", "text")
        help_texts = {
            "instrument": "The email goes to every student who can book this "
            "instrument. The number of students is in brackets.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        field = self.fields.get("instrument")
        if field is None:  # viewing a sent email, which is read-only
            return
        field.queryset = Instrument.objects.annotate(
            reach=Count(
                "students",
                filter=Q(students__is_active=True)
                & ~Q(students__email__endswith=TEST_USER_EMAIL_SUFFIX),
            )
        ).order_by("name")
        field.label_from_instance = lambda i: f"{i.name} ({i.reach})"

    def clean_instrument(self):
        instrument = self.cleaned_data["instrument"]
        if not recipients_of(instrument):
            raise forms.ValidationError(f"No student can book {instrument} yet.")
        return instrument


class InstrumentEmailAdmin(admin.ModelAdmin):
    form = InstrumentEmailForm
    list_display = ("subject", "instrument", "recipients", "sent_by", "date")
    list_filter = ("instrument",)
    search_fields = ("subject", "text")

    # Every staff account can send these, as with announcements
    def has_view_permission(self, request, obj=None):
        return request.user.is_staff

    def has_add_permission(self, request):
        return request.user.is_staff

    def has_change_permission(self, request, obj=None):
        # Once sent, an email cannot be changed
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        obj.sent_by = request.user
        super().save_model(request, obj, form, change)
        obj.recipients = queue_instrument_emails(obj)
        obj.save(update_fields=["recipients"])
        self.message_user(
            request,
            f"Sending to {obj.recipients} students who can book {obj.instrument}.",
        )
