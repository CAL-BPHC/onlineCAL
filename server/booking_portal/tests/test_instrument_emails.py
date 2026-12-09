from django.core import mail
from django.core.management import call_command
from django.test import Client, TestCase, override_settings

from ..factories import (
    FacultyFactory,
    InstrumentFactory,
    LabAssistantFactory,
    StudentFactory,
)
from ..mail import MAX_RECIPIENTS_PER_EMAIL
from ..models import CustomUser, InstrumentEmail
from ..models.email import EmailModel

ADD_URL = "/admin/booking_portal/instrumentemail/add/"
LOCMEM_BACKEND = "django.core.mail.backends.locmem.EmailBackend"


@override_settings(EMAIL_BACKEND=LOCMEM_BACKEND)
class InstrumentEmailTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.fesem = InstrumentFactory(name="FESEM")
        cls.nmr = InstrumentFactory(name="NMR")
        cls.faculty = FacultyFactory(email="faculty@hyderabad.bits-pilani.ac.in")
        cls.trained = [
            StudentFactory(email=f"s{i}@hyderabad.bits-pilani.ac.in") for i in range(3)
        ]
        cls.fesem.students.add(*cls.trained)
        # None of these may get a FESEM email
        cls.nmr.students.add(StudentFactory(email="nmr@hyderabad.bits-pilani.ac.in"))
        cls.fesem.students.add(
            StudentFactory(email="gone@hyderabad.bits-pilani.ac.in", is_active=False),
            StudentFactory(email="tester@email.com"),
        )
        cls.lab_assistant = LabAssistantFactory(
            email="asst@hyderabad.bits-pilani.ac.in",
            role=CustomUser.Role.LAB_ASSISTANT,
            is_staff=True,
        )

    def client_for(self, user):
        client = Client()
        client.force_login(user)
        return client

    def send(self, user, **data):
        return self.client_for(user).post(
            ADD_URL,
            {"instrument": self.fesem.pk, "subject": "Hi", "text": "Hello"} | data,
        )

    def queued(self):
        return EmailModel.objects.filter(email_type=EmailModel.INSTRUMENT_EMAIL)

    def test_goes_only_to_active_students_who_can_book_the_instrument(self):
        response = self.client_for(self.lab_assistant).post(
            ADD_URL,
            {"instrument": self.fesem.pk, "subject": "FESEM is down", "text": "Hi"},
            follow=True,
        )

        self.assertRedirects(response, "/admin/booking_portal/instrumentemail/")
        self.assertContains(response, "Sending to 3 students who can book FESEM.")
        (email,) = self.queued()
        self.assertEqual(email.receiver, None)
        self.assertEqual(
            set(email.bcc_list), {student.email for student in self.trained}
        )
        self.assertEqual(email.subject, "FESEM is down")
        sent = InstrumentEmail.objects.get()
        self.assertEqual(sent.sent_by_id, self.lab_assistant.pk)
        self.assertEqual(sent.recipients, 3)

    def test_email_has_the_message_and_says_why_it_was_received(self):
        self.send(self.lab_assistant, text="Back on <b>Monday</b>.\nSee you.")

        email = self.queued().get()
        self.assertIn("Back on <b>Monday</b>.\nSee you.", email.text)
        self.assertIn("because you can book FESEM", email.text)
        self.assertIn("Back on &lt;b&gt;Monday&lt;/b&gt;.<br>See you.", email.text_html)
        self.assertNotIn("Dear", email.text)

    def test_students_are_batched_in_bcc(self):
        extra = MAX_RECIPIENTS_PER_EMAIL - len(self.trained) + 1
        self.fesem.students.add(
            *[
                StudentFactory(email=f"x{i}@hyderabad.bits-pilani.ac.in")
                for i in range(extra)
            ]
        )

        self.send(self.lab_assistant)

        counts = [email.recipient_count for email in self.queued().order_by("pk")]
        self.assertEqual(counts, [MAX_RECIPIENTS_PER_EMAIL, 1])
        self.assertEqual(InstrumentEmail.objects.get().recipients, 101)

    def test_sendemails_delivers_it_in_bcc(self):
        self.send(self.lab_assistant)

        call_command("sendemails")

        (message,) = mail.outbox
        self.assertEqual(set(message.bcc), {s.email for s in self.trained})
        self.assertEqual(message.to, [])

    def test_an_instrument_no_student_can_book_is_refused(self):
        nobody = InstrumentFactory(name="Glovebox")

        response = self.send(self.lab_assistant, instrument=nobody.pk)

        self.assertContains(response, "No student can book Glovebox yet.")
        self.assertFalse(InstrumentEmail.objects.exists())
        self.assertFalse(self.queued().exists())

    def test_the_instrument_list_shows_how_many_students_each_reaches(self):
        client = self.client_for(self.lab_assistant)

        response = client.get(ADD_URL)

        self.assertContains(response, ">FESEM (3)<")
        self.assertContains(response, ">NMR (1)<")

    def test_every_staff_account_can_send(self):
        portal_admin = CustomUser.objects.create(
            email="admin@hyderabad.bits-pilani.ac.in",
            role=CustomUser.Role.PORTAL_ADMIN,
            is_staff=True,
        )
        superuser = CustomUser.objects.create_superuser(
            email="root@hyderabad.bits-pilani.ac.in", password="x", name="Root"
        )
        staff_faculty = FacultyFactory(
            email="stafffaculty@hyderabad.bits-pilani.ac.in", is_staff=True
        )
        for user in (portal_admin, superuser, staff_faculty):
            with self.subTest(user=user.email):
                self.assertEqual(self.send(user).status_code, 302)
        self.assertEqual(InstrumentEmail.objects.count(), 3)

    def test_no_one_else_can_send(self):
        for user in (self.trained[0], self.faculty):
            with self.subTest(user=user.email):
                response = self.send(user)
                self.assertRedirects(
                    response,
                    f"/admin/login/?next={ADD_URL}",
                    fetch_redirect_response=False,
                )
        self.assertFalse(InstrumentEmail.objects.exists())

    def test_a_sent_email_cannot_be_changed_or_deleted(self):
        self.send(self.lab_assistant)
        sent = InstrumentEmail.objects.get()
        client = self.client_for(self.lab_assistant)
        url = f"/admin/booking_portal/instrumentemail/{sent.pk}/"

        client.post(
            f"{url}change/", {"instrument": self.nmr.pk, "subject": "x", "text": "y"}
        )
        client.post(f"{url}delete/", {"post": "yes"})

        sent.refresh_from_db()
        self.assertEqual((sent.subject, sent.instrument), ("Hi", self.fesem))
        self.assertEqual(client.get(f"{url}change/").status_code, 200)

    def test_staff_can_copy_the_addresses_an_email_would_go_to(self):
        response = self.client_for(self.lab_assistant).get(
            f"/admin/booking_portal/instrumentemail/recipients/{self.fesem.pk}/"
        )

        self.assertEqual(
            response.content.decode(),
            ", ".join(sorted(student.email for student in self.trained)),
        )

    def test_no_one_else_can_copy_the_addresses(self):
        response = self.client_for(self.faculty).get(
            f"/admin/booking_portal/instrumentemail/recipients/{self.fesem.pk}/"
        )

        self.assertEqual(response.status_code, 302)
        self.assertNotIn(self.trained[0].email, response.content.decode())

    def test_the_copy_button_is_on_the_send_form_only(self):
        client = self.client_for(self.lab_assistant)
        self.send(self.lab_assistant)
        sent = InstrumentEmail.objects.get()

        self.assertContains(client.get(ADD_URL), 'id="copy-emails"')
        self.assertNotContains(
            client.get(f"/admin/booking_portal/instrumentemail/{sent.pk}/change/"),
            'id="copy-emails"',
        )
