from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("book-machine/<int:instr_id>", views.book_machine, name="book-machine"),
    path("email/", views.email, name="email"),
    path("instrument-list/", views.instrument_list, name="instrument-list"),
    path("view-slots/", views.slot_list, name="slot-list"),
    path("faculty/", views.faculty_portal, name="faculty_portal"),
    path(
        "faculty/requests", views.faculty_request_portal, name="faculty_request_portal"
    ),
    path(
        "faculty/usage-summary",
        views.faculty_usage_summary,
        name="faculty_usage_summary",
    ),
    path("lab-assistant/", views.lab_assistant_portal, name="lab_assistant"),
    path(
        "lab-assistant/faculty",
        views.lab_assistant_faculty_portal,
        name="lab_assistant_faculty_portal",
    ),
    path("student/", views.student_portal, name="student"),
    path("department/", views.department_portal, name="department_portal"),
    path(
        "department/usage-summary",
        views.department_usage_summary,
        name="department_usage_summary",
    ),
    path(
        "requests_faculty/accept/<int:id>",
        views.faculty_request_accept,
        name="faculty_request_accept",
    ),
    path(
        "requests_faculty/reject/<int:id>",
        views.faculty_request_reject,
        name="faculty_request_reject",
    ),
    path(
        "requests_assistant/accept/<int:id>",
        views.lab_assistant_accept,
        name="lab_assistant_request_accept",
    ),
    path(
        "requests_assistant/reject/<int:id>",
        views.lab_assistant_reject,
        name="lab_assistant_request_reject",
    ),
    path("application/view/<int:id>", views.show_application, name="view-application"),
    path("application/edit/remarks/<int:id>", views.add_remarks, name="add_remarks"),
    path("admin-portal/", views.admin_portal, name="admin_portal"),
    path("admin-portal/create/student", views.create_student, name="create_student"),
    path("admin-portal/create/faculty", views.create_faculty, name="create_faculty"),
    path("admin-portal/get/faculty", views.get_faculty, name="get_faculty"),
    path(
        "admin-portal/instrument-access",
        views.instrument_access,
        name="instrument_access",
    ),
    path(
        "admin-portal/instrument-access/download",
        views.instrument_access_download,
        name="instrument_access_download",
    ),
    path(
        "admin-portal/instrument-access/<int:student_id>",
        views.student_instruments,
        name="student_instruments",
    ),
    path("about-us/", views.about_us, name="about_us"),
    path("guidelines/", views.guidelines, name="guidelines"),
    path("announcements/", views.announcements, name="announcements"),
    path("profile", views.user_profile, name="profile"),
]
