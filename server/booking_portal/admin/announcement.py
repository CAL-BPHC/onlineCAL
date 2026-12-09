from django.contrib import admin
from django.template.loader import render_to_string
from django.urls import reverse

from booking_portal.mail import queue_bcc_emails
from booking_portal.models import CustomUser
from booking_portal.models.email import EmailModel


def queue_announcement_emails(announcement):
    """
    Notify every active user about a new announcement.
    Returns the number of emails queued.
    """
    context = {
        "announcement_text": announcement.text,
        "announcement_url": "https://onlinecif.bits-hyderabad.ac.in"
        + reverse("announcements"),
    }
    recipients = list(
        CustomUser.objects.filter(is_active=True)
        # Skip sending announcements to test users
        .exclude(email__endswith="@email.com")
        .order_by("email")
        .values_list("email", flat=True)
    )
    return queue_bcc_emails(
        recipients,
        subject=f"New CIF Announcement: {announcement.title}",
        text=render_to_string("email/new_announcement.txt", context),
        text_html=render_to_string("email/new_announcement.html", context),
        email_type=EmailModel.NEW_ANNOUNCEMENT,
    )


class AnnouncementAdmin(admin.ModelAdmin):
    def response_add(self, request, obj, post_url_continue=None):
        queue_announcement_emails(obj)
        return super().response_add(request, obj, post_url_continue)
