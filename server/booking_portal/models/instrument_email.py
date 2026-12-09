from django.conf import settings
from django.db import models


class InstrumentEmail(models.Model):
    """An email from staff to every student who can book one instrument."""

    instrument = models.ForeignKey("Instrument", on_delete=models.PROTECT)
    subject = models.CharField(max_length=200)
    text = models.TextField(verbose_name="Message")
    date = models.DateTimeField(auto_now_add=True)
    sent_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, editable=False
    )
    recipients = models.PositiveIntegerField(
        default=0, editable=False, help_text="Students it was sent to"
    )

    class Meta:
        verbose_name = "Instrument email"
        verbose_name_plural = "Instrument emails"

    def __str__(self):
        return f"{self.subject} ({self.instrument})"
