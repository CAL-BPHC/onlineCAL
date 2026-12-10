import csv
import json
import re
from http import HTTPStatus

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.hashers import make_password
from django.core.paginator import Paginator
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.defaultfilters import pluralize
from django.utils.http import content_disposition_header
from django.utils.text import Truncator
from django.utils.timezone import localdate
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from booking_portal import permissions
from booking_portal.forms.portal import (
    BulkInstrumentAccessForm,
    InstrumentAccessForm,
    StudentSearchForm,
)
from booking_portal.models import Department, Faculty, Instrument, Student

STUDENTS_PER_PAGE = 25


@login_required
def admin_portal(request):
    return redirect("/admin")


@csrf_exempt
@require_POST
def create_student(request):
    api_key = request.headers.get("X-OnlineCIF-API-Key")
    if not api_key or api_key != settings.API_KEY:
        return JsonResponse(
            {"error": "Invalid API key"},
            status=HTTPStatus.UNAUTHORIZED,
        )

    try:
        data = json.loads(request.body)
        email = data.get("email")
        name = data.get("name")
        supervisor_email = data.get("supervisor_email")
    except json.JSONDecodeError:
        return JsonResponse(
            {"error": "Invalid JSON"},
            status=HTTPStatus.BAD_REQUEST,
        )

    if not all([email, name, supervisor_email]):
        return JsonResponse(
            {"error": "Missing required parameters"},
            status=HTTPStatus.BAD_REQUEST,
        )

    supervisor = Faculty.objects.filter(email=supervisor_email).first()
    if not supervisor:
        return JsonResponse(
            {"error": "Supervisor with this email does not exist"},
            status=HTTPStatus.NOT_FOUND,
        )

    raw_password = Student.objects.make_random_password(12)

    if Student.objects.filter(email=email).exists():
        existing = True
        student = Student.objects.get(email=email)
        student.name = name
        student.supervisor = supervisor
        student.password = make_password(raw_password)
        student.save()
    else:
        existing = False
        Student.objects.create(
            email=email,
            name=name,
            supervisor=supervisor,
            password=make_password(raw_password),
        )

    return JsonResponse(
        {
            "success": True,
            "email": email,
            "password": raw_password,
            "existing": existing,
        },
        status=HTTPStatus.CREATED,
    )


@csrf_exempt
@require_POST
def create_faculty(request):
    api_key = request.headers.get("X-OnlineCIF-API-Key")
    if not api_key or api_key != settings.API_KEY:
        return JsonResponse(
            {"error": "Invalid API key"},
            status=HTTPStatus.UNAUTHORIZED,
        )

    try:
        data = json.loads(request.body)
        email = data.get("email")
        name = data.get("name")
        department_email = data.get("department_email")
    except json.JSONDecodeError:
        return JsonResponse(
            {"error": "Invalid JSON"},
            status=HTTPStatus.BAD_REQUEST,
        )

    if not all([email, name, department_email]):
        return JsonResponse(
            {"error": "Missing required parameters"},
            status=HTTPStatus.BAD_REQUEST,
        )

    if Faculty.objects.filter(email=email).exists():
        return JsonResponse(
            {"error": "Faculty with this email already exists"},
            status=HTTPStatus.CONFLICT,
        )

    department = Department.objects.filter(email=department_email).first()

    if not department:
        return JsonResponse(
            {"error": "Department with this email does not exist"},
            status=HTTPStatus.NOT_FOUND,
        )

    raw_password = Faculty.objects.make_random_password(12)

    Faculty.objects.create(
        email=email,
        name=name,
        department=department,
        password=make_password(raw_password),
    )

    return JsonResponse(
        {
            "success": True,
            "email": email,
            "password": raw_password,
        },
        status=HTTPStatus.CREATED,
    )


@csrf_exempt
@require_GET
def get_faculty(request):
    api_key = request.headers.get("X-OnlineCIF-API-Key")
    if not api_key or api_key != settings.API_KEY:
        return JsonResponse(
            {"error": "Invalid API key"},
            status=HTTPStatus.UNAUTHORIZED,
        )

    faculty_emails = list(Faculty.objects.values_list("email", flat=True))
    if not faculty_emails:
        return JsonResponse(
            {"error": "No faculties found"},
            status=HTTPStatus.NOT_FOUND,
        )

    return JsonResponse(
        {
            "success": True,
            "faculty": faculty_emails,
        },
        status=HTTPStatus.OK,
    )


@login_required
@user_passes_test(permissions.is_portal_admin)
def instrument_access(request):
    """Every active student and what they may book, to find whose to change.

    Ticking several students assigns or revokes one instrument for all of them.
    """
    if request.method == "POST":
        form = BulkInstrumentAccessForm(request.POST)
        # the page posts to its own address, filters included
        filters = StudentSearchForm(request.GET)
        if not form.is_valid():
            messages.error(
                request, "Tick at least one student and choose an instrument."
            )
        elif form.cleaned_data["all_matching"] and not filters.is_valid():
            # never fall back to every student
            messages.error(request, "The filters are out of date. Filter again.")
        else:
            instrument = form.cleaned_data["instrument"]
            if form.cleaned_data["all_matching"]:
                students = list(filtered_students(filters))
            else:
                students = form.cleaned_data["students"]
            ticked = f"{len(students)} student{pluralize(len(students))}"
            if form.cleaned_data["action"] == InstrumentAccessForm.ASSIGN:
                instrument.students.add(*students)
                messages.success(request, f"{ticked} can now book {instrument}.")
            else:
                instrument.students.remove(*students)
                messages.success(request, f"{ticked} can no longer book {instrument}.")
        return redirect(request.get_full_path())

    form = StudentSearchForm(request.GET)
    return render(
        request,
        "booking_portal/portal_forms/instrument_access.html",
        {
            "form": form,
            "page_obj": Paginator(filtered_students(form), STUDENTS_PER_PAGE).get_page(
                request.GET.get("page")
            ),
            "filtered": form.is_valid() and any(form.cleaned_data.values()),
            "instruments": Instrument.objects.all(),
            "user_type": permissions.get_user_type(request.user),
        },
    )


@login_required
@user_passes_test(permissions.is_portal_admin)
def instrument_access_download(request):
    """The filtered students of the instrument access page, as a spreadsheet."""
    form = StudentSearchForm(request.GET)
    students = filtered_students(form)
    filename = f"Instrument access {localdate()}"
    if form.is_valid() and form.describe():
        # the filters, as far as a file name can hold them
        filters = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "", form.describe())
        filename += f" ({Truncator(filters).chars(150)})"
    response = HttpResponse(
        content_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition": content_disposition_header(
                as_attachment=True, filename=f"{filename}.csv"
            )
        },
    )
    # A byte order mark, so Excel reads names as UTF-8
    response.write("\ufeff")
    writer = csv.writer(response)
    writer.writerow(
        [
            "Student",
            "Student email",
            "Supervisor",
            "Supervisor email",
            "Department",
            "Can book",
        ]
    )
    for student in students:
        department = student.supervisor.department
        writer.writerow(
            [
                student.name,
                student.email,
                student.supervisor.name,
                student.supervisor.email,
                department.name if department else "",
                ", ".join(instrument.name for instrument in student.instruments.all()),
            ]
        )
    return response


def filtered_students(form):
    """The active students on the instrument access page, narrowed by its filters"""
    students = (
        Student.objects.filter(is_active=True)
        .select_related("supervisor__department")
        .prefetch_related("instruments")
        .order_by("name", "pk")
    )
    return form.filter(students) if form.is_valid() else students


@login_required
@user_passes_test(permissions.is_portal_admin)
def student_instruments(request, student_id):
    """Assign a student an instrument once they are trained on it, or revoke it."""
    student = get_object_or_404(
        Student.objects.select_related("supervisor"), pk=student_id
    )
    if request.method == "POST":
        form = InstrumentAccessForm(request.POST)
        if form.is_valid():
            instrument = form.cleaned_data["instrument"]
            # one instrument at a time, so two admins changing the same student
            # at once do not undo each other
            if form.cleaned_data["action"] == InstrumentAccessForm.ASSIGN:
                student.instruments.add(instrument)
                messages.success(request, f"{student.name} can now book {instrument}.")
            else:
                student.instruments.remove(instrument)
                messages.success(
                    request, f"{student.name} can no longer book {instrument}."
                )
        else:
            messages.error(request, "Choose an instrument first.")
        return redirect(request.get_full_path())

    return render(
        request,
        "booking_portal/portal_forms/student_instruments.html",
        {
            "student": student,
            "assigned": student.instruments.all(),
            "unassigned": Instrument.objects.exclude(students=student),
            "user_type": permissions.get_user_type(request.user),
        },
    )
