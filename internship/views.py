import json
import re
from datetime import datetime, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth import logout
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.admin.views.decorators import staff_member_required
from .models import Student



def home(request):
    return render(request, 'index.html')


def api_register(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    full_name = (data.get('full_name') or '').strip()
    email = (data.get('email') or '').strip().lower()
    mobile = (data.get('mobile') or '').strip()
    password = data.get('password') or ''
    college = (data.get('college') or '').strip()
    department = (data.get('department') or '').strip()
    degree = (data.get('degree') or '').strip()
    roll_number = (data.get('roll_number') or '').strip()
    year_of_study = str(data.get('year_of_study') or '').strip()
    semester = str(data.get('semester') or '').strip()
    domain = (data.get('domain') or '').strip()
    mode = (data.get('mode') or '').strip()

    if not all([full_name, email, mobile, password, college, department, degree, roll_number, year_of_study, semester, domain, mode]):
        return JsonResponse({'error': 'Please fill all required fields.'}, status=400)

    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', email):
        return JsonResponse({'error': 'Enter a valid email address.'}, status=400)

    if Student.objects.filter(email=email).exists():
        return JsonResponse({'error': 'Email is already registered.'}, status=400)

    if len(password) < 8:
        return JsonResponse({'error': 'Password must be at least 8 characters.'}, status=400)

    if not re.fullmatch(r'[6-9]\d{9}', mobile):
        return JsonResponse({'error': 'Enter a valid 10-digit Indian mobile number starting with 6–9.'}, status=400)

    if not re.fullmatch(r'\d{1,15}', roll_number):
        return JsonResponse({'error': 'Roll number must be numeric and up to 15 digits.'}, status=400)

    valid_semesters = {'1': ('1', '2'), '2': ('3', '4'), '3': ('5', '6'), '4': ('7', '8')}
    if year_of_study not in valid_semesters or semester not in valid_semesters[year_of_study]:
        return JsonResponse({'error': 'Selected semester does not match the year of study.'}, status=400)

    if mode not in ('Online', 'Offline', 'Hybrid'):
        return JsonResponse({'error': 'Select a valid internship mode.'}, status=400)

    try:
        duration_days = int(data.get('duration_days'))
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Duration must be a number.'}, status=400)

    if not (15 <= duration_days <= 90):
        return JsonResponse({'error': 'Duration must be between 15 and 90 days.'}, status=400)

    starting_date_str = (data.get('starting_date') or '').strip()
    starting_date = None
    ending_date = None
    if starting_date_str:
        try:
            starting_date = datetime.strptime(starting_date_str, '%Y-%m-%d').date()
            ending_date = starting_date + timedelta(days=duration_days - 1)
        except ValueError:
            return JsonResponse({'error': 'Invalid starting date.'}, status=400)

    student = Student.objects.create(
        full_name=full_name,
        email=email,
        mobile=mobile,
        password=make_password(password),
        college=college,
        department=department,
        degree=degree,
        roll_number=roll_number,
        year_of_study=year_of_study,
        semester=semester,
        domain=domain,
        mode=mode,
        duration_days=duration_days,
        starting_date=starting_date,
        ending_date=ending_date,
    )

    request.session['student_id'] = student.id
    return JsonResponse({
        'message': 'Registration successful!',
        'redirect': '/student-dashboard'
    }, status=201)


def api_login(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    email = (data.get('email') or '').strip().lower()
    password = data.get('password') or ''

    try:
        student = Student.objects.get(email=email)
    except Student.DoesNotExist:
        return JsonResponse({'error': 'Invalid email or password.'}, status=401)

    if not check_password(password, student.password):
        return JsonResponse({'error': 'Invalid email or password.'}, status=401)

    request.session['student_id'] = student.id
    return JsonResponse({
        'message': 'Login successful!',
        'redirect': '/student-dashboard'
    })


def student_dashboard(request):
    student_id = request.session.get('student_id')
    if not student_id:
        return redirect('home')
    student = get_object_or_404(Student, id=student_id)
    return render(request, 'dashboard.html', {'student': student})


@staff_member_required
def admin_dashboard(request):
    active_status = request.GET.get('status', '')
    students = Student.objects.all().order_by('-created_at')
    if active_status in ('Pending', 'Approved', 'Rejected'):
        students = students.filter(status=active_status)

    context = {
        'students': students,
        'active_status': active_status,
        'total_count': Student.objects.count(),
        'pending_count': Student.objects.filter(status='Pending').count(),
        'approved_count': Student.objects.filter(status='Approved').count(),
        'rejected_count': Student.objects.filter(status='Rejected').count(),
    }
    return render(request, 'admin_dashboard.html', context)


@staff_member_required
def admin_update_status(request, student_id):
    if request.method == 'POST':
        student = get_object_or_404(Student, id=student_id)
        new_status = request.POST.get('status')
        if new_status in ('Pending', 'Approved', 'Rejected'):
            student.status = new_status
            student.save()
    return redirect('admin_dashboard')


def logout_view(request):
    request.session.flush()
    logout(request)
    return redirect('home')