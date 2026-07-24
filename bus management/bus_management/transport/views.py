import csv
import uuid
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.utils import timezone
from django.http import HttpResponse, Http404

from .models import Bus, Route, Driver, Student, BusPass, SeatAllocation, FeePayment
from .forms import (
    BusForm, RouteForm, DriverForm, StudentSignUpForm, PassApplicationForm, FeePaymentForm
)


def staff_required(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


def home(request):
    if request.user.is_authenticated:
        if staff_required(request.user):
            return redirect('dashboard')
        return redirect('student_dashboard')

    routes = Route.objects.all()[:6]
    buses_count = Bus.objects.count()
    routes_count = Route.objects.count()
    students_count = Student.objects.count()

    context = {
        'routes': routes,
        'buses_count': buses_count,
        'routes_count': routes_count,
        'students_count': students_count,
    }
    return render(request, 'transport/home.html', context)


def user_login(request):
    if request.user.is_authenticated:
        if staff_required(request.user):
            return redirect('dashboard')
        return redirect('student_dashboard')

    if request.method == 'POST':
        u_name = request.POST.get('username', '').strip()
        p_word = request.POST.get('password', '').strip()
        user = authenticate(request, username=u_name, password=p_word)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            if staff_required(user):
                return redirect('dashboard')
            return redirect('student_dashboard')
        else:
            messages.error(request, "Invalid username or password. Please try again.")

    return render(request, 'transport/login.html')


def user_signup(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = StudentSignUpForm(request.POST)
        if form.is_valid():
            u_name = form.cleaned_data['username']
            p_word = form.cleaned_data['password']
            first_name = form.cleaned_data['first_name']
            last_name = form.cleaned_data['last_name']
            email = form.cleaned_data['email']

            user = User.objects.create_user(
                username=u_name,
                password=p_word,
                first_name=first_name,
                last_name=last_name,
                email=email
            )

            student = form.save(commit=False)
            student.user = user
            student.save()

            login(request, user)
            messages.success(request, "Registration successful! You are now logged in.")
            return redirect('student_dashboard')
    else:
        form = StudentSignUpForm()

    return render(request, 'transport/signup.html', {'form': form})


def user_logout(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


@login_required
def dashboard(request):
    if not staff_required(request.user):
        return redirect('student_dashboard')

    total_buses = Bus.objects.count()
    total_routes = Route.objects.count()
    total_drivers = Driver.objects.count()
    pending_passes = BusPass.objects.filter(status='Pending')
    approved_passes = BusPass.objects.filter(status='Approved')
    recent_passes = BusPass.objects.select_related('student', 'route').order_by('-id')[:10]

    revenue_total = sum(p.amount for p in FeePayment.objects.all())

    context = {
        'total_buses': total_buses,
        'total_routes': total_routes,
        'total_drivers': total_drivers,
        'pending_count': pending_passes.count(),
        'approved_count': approved_passes.count(),
        'recent_passes': recent_passes,
        'pending_passes': pending_passes,
        'revenue_total': revenue_total,
    }
    return render(request, 'transport/dashboard.html', context)


@login_required
def student_dashboard(request):
    student = getattr(request.user, 'student_profile', None)
    if not student:
        if staff_required(request.user):
            return redirect('dashboard')
        messages.error(request, "Student profile not found.")
        return redirect('home')

    passes = BusPass.objects.filter(student=student).order_by('-id')
    routes = Route.objects.all()

    context = {
        'student': student,
        'passes': passes,
        'routes': routes,
    }
    return render(request, 'transport/student_dashboard.html', context)


# --- ROUTE CRUD ---

@login_required
def route_list(request):
    routes = Route.objects.all()
    return render(request, 'transport/route_list.html', {'routes': routes, 'is_admin': staff_required(request.user)})


@login_required
def route_create(request):
    if not staff_required(request.user):
        return redirect('student_dashboard')
    form = RouteForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'New route created successfully.')
        return redirect('route_list')
    return render(request, 'transport/route_form.html', {'form': form, 'title': 'Create New Route'})


@login_required
def route_edit(request, route_id):
    if not staff_required(request.user):
        return redirect('student_dashboard')
    route = get_object_or_404(Route, id=route_id)
    form = RouteForm(request.POST or None, instance=route)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Route updated successfully.')
        return redirect('route_list')
    return render(request, 'transport/route_form.html', {'form': form, 'title': f'Edit Route: {route.name}'})


@login_required
def route_delete(request, route_id):
    if not staff_required(request.user):
        return redirect('student_dashboard')
    route = get_object_or_404(Route, id=route_id)
    route.delete()
    messages.success(request, 'Route deleted successfully.')
    return redirect('route_list')


# --- BUS CRUD ---

@login_required
def bus_list(request):
    buses = Bus.objects.select_related('assigned_route').all()
    return render(request, 'transport/bus_list.html', {'buses': buses, 'is_admin': staff_required(request.user)})


@login_required
def bus_create(request):
    if not staff_required(request.user):
        return redirect('student_dashboard')
    form = BusForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Bus added successfully.')
        return redirect('bus_list')
    return render(request, 'transport/bus_form.html', {'form': form, 'title': 'Add New Bus'})


@login_required
def bus_edit(request, bus_id):
    if not staff_required(request.user):
        return redirect('student_dashboard')
    bus = get_object_or_404(Bus, id=bus_id)
    form = BusForm(request.POST or None, instance=bus)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Bus details updated successfully.')
        return redirect('bus_list')
    return render(request, 'transport/bus_form.html', {'form': form, 'title': f'Edit Bus: {bus.registration_number}'})


@login_required
def bus_delete(request, bus_id):
    if not staff_required(request.user):
        return redirect('student_dashboard')
    bus = get_object_or_404(Bus, id=bus_id)
    bus.delete()
    messages.success(request, 'Bus deleted successfully.')
    return redirect('bus_list')


@login_required
def bus_seat_map(request, bus_id):
    bus = get_object_or_404(Bus, id=bus_id)
    allocations = SeatAllocation.objects.filter(bus=bus).select_related('bus_pass__student__user')
    allocated_map = {alloc.seat_number: alloc for alloc in allocations}

    seats_list = []
    for num in range(1, bus.capacity + 1):
        alloc = allocated_map.get(num)
        seats_list.append({
            'number': num,
            'is_taken': bool(alloc),
            'student_name': alloc.bus_pass.student.user.get_full_name() if alloc else '',
            'college_id': alloc.bus_pass.student.college_id if alloc else '',
        })

    return render(request, 'transport/seat_allocation.html', {
        'bus': bus,
        'seats_list': seats_list,
        'total_taken': len(allocated_map),
    })


# --- DRIVER CRUD ---

@login_required
def driver_list(request):
    drivers = Driver.objects.select_related('assigned_bus').all()
    return render(request, 'transport/driver_list.html', {'drivers': drivers, 'is_admin': staff_required(request.user)})


@login_required
def driver_create(request):
    if not staff_required(request.user):
        return redirect('student_dashboard')
    form = DriverForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Driver profile created.')
        return redirect('driver_list')
    return render(request, 'transport/driver_form.html', {'form': form, 'title': 'Register New Driver'})


@login_required
def driver_edit(request, driver_id):
    if not staff_required(request.user):
        return redirect('student_dashboard')
    driver = get_object_or_404(Driver, id=driver_id)
    form = DriverForm(request.POST or None, instance=driver)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Driver details updated.')
        return redirect('driver_list')
    return render(request, 'transport/driver_form.html', {'form': form, 'title': f'Edit Driver: {driver.name}'})


@login_required
def driver_delete(request, driver_id):
    if not staff_required(request.user):
        return redirect('student_dashboard')
    driver = get_object_or_404(Driver, id=driver_id)
    driver.delete()
    messages.success(request, 'Driver profile deleted.')
    return redirect('driver_list')


# --- STUDENT LIST (ADMIN) ---

@login_required
def student_list(request):
    if not staff_required(request.user):
        return redirect('student_dashboard')
    students = Student.objects.select_related('user').all()
    return render(request, 'transport/student_list.html', {'students': students})


# --- BUS PASS APPLICATION & APPROVAL WORKFLOW ---

@login_required
def apply_pass(request):
    student = getattr(request.user, 'student_profile', None)
    if not student:
        messages.error(request, "Only registered students can apply for a bus pass.")
        return redirect('home')

    if request.method == 'POST':
        full_name = request.POST.get('student_name', '').strip()
        college_id = request.POST.get('college_id', '').strip()
        department = request.POST.get('department', '').strip()
        boarding_point = request.POST.get('boarding_point', '').strip()
        route_id = request.POST.get('route')

        if full_name:
            names = full_name.split(' ', 1)
            request.user.first_name = names[0]
            request.user.last_name = names[1] if len(names) > 1 else ''
            request.user.save()

        if college_id:
            student.college_id = college_id
        if department:
            student.department = department
        if boarding_point:
            student.boarding_point = boarding_point
        student.save()

        route = Route.objects.filter(id=route_id).first()
        if route:
            expire_date = timezone.now().date() + timedelta(days=180)
            bus_pass = BusPass.objects.create(
                student=student,
                route=route,
                expire_date=expire_date,
                status='Pending'
            )
            messages.success(request, f"Bus Pass Application #{bus_pass.pass_number} submitted for {student.user.get_full_name()} ({student.college_id})!")
            return redirect('student_dashboard')
        else:
            messages.error(request, "Please select a valid bus route.")

    routes = Route.objects.all()
    return render(request, 'transport/apply_pass.html', {'routes': routes, 'student': student})


@login_required
def approve_pass(request, pass_id):
    if not staff_required(request.user):
        return redirect('student_dashboard')

    bus_pass = get_object_or_404(BusPass, id=pass_id)
    bus_pass.status = 'Approved'

    # Auto-assign bus and seat
    buses = Bus.objects.filter(assigned_route=bus_pass.route, status='Active')
    assigned_bus = None
    for b in buses:
        if b.allocated_seats_count < b.capacity:
            assigned_bus = b
            break

    if not assigned_bus:
        # Fallback to any active bus
        for b in Bus.objects.filter(status='Active'):
            if b.allocated_seats_count < b.capacity:
                assigned_bus = b
                break

    if assigned_bus:
        bus_pass.bus = assigned_bus
        bus_pass.save()

        # Find first open seat number
        taken_seats = set(SeatAllocation.objects.filter(bus=assigned_bus, status='Allocated').values_list('seat_number', flat=True))
        allocated_seat_num = 1
        for s in range(1, assigned_bus.capacity + 1):
            if s not in taken_seats:
                allocated_seat_num = s
                break

        SeatAllocation.objects.update_or_create(
            bus_pass=bus_pass,
            defaults={
                'bus': assigned_bus,
                'seat_number': allocated_seat_num,
                'status': 'Allocated'
            }
        )
        messages.success(request, f"Pass {bus_pass.pass_number} approved! Seat #{allocated_seat_num} assigned on Bus {assigned_bus.registration_number}.")
    else:
        bus_pass.save()
        messages.warning(request, f"Pass approved, but all buses on this route are at maximum capacity! Student placed on Waitlist.")

    return redirect('dashboard')


@login_required
def reject_pass(request, pass_id):
    if not staff_required(request.user):
        return redirect('student_dashboard')

    bus_pass = get_object_or_404(BusPass, id=pass_id)
    bus_pass.status = 'Rejected'
    bus_pass.save()
    messages.info(request, f"Pass {bus_pass.pass_number} has been rejected.")
    return redirect('dashboard')


@login_required
def delete_pass(request, pass_id):
    bus_pass = get_object_or_404(BusPass, id=pass_id)
    is_staff = staff_required(request.user)
    student = getattr(request.user, 'student_profile', None)

    if not is_staff and (not student or bus_pass.student != student):
        messages.error(request, "Permission denied.")
        return redirect('student_dashboard')

    pass_no = bus_pass.pass_number
    bus_pass.delete()
    messages.success(request, f"Bus Pass #{pass_no} deleted successfully.")

    if is_staff:
        return redirect('dashboard')
    return redirect('student_dashboard')


@login_required
def delete_student(request, student_id):
    if not staff_required(request.user):
        return redirect('student_dashboard')

    student = get_object_or_404(Student, id=student_id)
    user = student.user
    roll = student.college_id
    student.delete()
    user.delete()
    messages.success(request, f"Student profile ({roll}) deleted successfully.")
    return redirect('student_list')


@login_required
def renew_pass(request, pass_id):
    student = getattr(request.user, 'student_profile', None)
    bus_pass = get_object_or_404(BusPass, id=pass_id)
    if student and bus_pass.student != student and not staff_required(request.user):
        messages.error(request, "Permission denied.")
        return redirect('student_dashboard')

    bus_pass.expire_date = timezone.now().date() + timedelta(days=180)
    bus_pass.status = 'Pending'
    bus_pass.save()
    messages.success(request, f"Bus Pass {bus_pass.pass_number} renewal submitted for approval.")
    return redirect('student_dashboard')


@login_required
def print_pass(request, pass_id):
    bus_pass = get_object_or_404(BusPass, id=pass_id)
    student = getattr(request.user, 'student_profile', None)

    if not staff_required(request.user) and (not student or bus_pass.student != student):
        messages.error(request, "You are not authorized to view this bus pass.")
        return redirect('student_dashboard')

    seat = getattr(bus_pass, 'seat_allocation', None)

    context = {
        'pass': bus_pass,
        'seat': seat,
    }
    return render(request, 'transport/pass_print.html', context)


@login_required
def edit_pass_route(request, pass_id):
    bus_pass = get_object_or_404(BusPass, id=pass_id)
    is_staff = staff_required(request.user)
    student = getattr(request.user, 'student_profile', None)

    if not is_staff and (not student or bus_pass.student != student):
        messages.error(request, "Permission denied.")
        return redirect('student_dashboard')

    if request.method == 'POST':
        route_id = request.POST.get('route')
        new_route = get_object_or_404(Route, id=route_id)
        bus_pass.route = new_route

        # If Admin, allow selecting specific bus and seat number manually as well
        if is_staff:
            bus_id = request.POST.get('bus')
            seat_num = request.POST.get('seat_number')

            if bus_id:
                selected_bus = Bus.objects.filter(id=bus_id).first()
                bus_pass.bus = selected_bus
            
            if bus_pass.bus and seat_num:
                seat_num = int(seat_num)
                SeatAllocation.objects.update_or_create(
                    bus_pass=bus_pass,
                    defaults={
                        'bus': bus_pass.bus,
                        'seat_number': seat_num,
                        'status': 'Allocated'
                    }
                )
        else:
            # Automatic re-allocation for student route change
            buses = Bus.objects.filter(assigned_route=new_route, status='Active')
            assigned_bus = None
            for b in buses:
                if b.allocated_seats_count < b.capacity:
                    assigned_bus = b
                    break
            
            if assigned_bus:
                bus_pass.bus = assigned_bus
                taken_seats = set(SeatAllocation.objects.filter(bus=assigned_bus, status='Allocated').values_list('seat_number', flat=True))
                allocated_seat_num = 1
                for s in range(1, assigned_bus.capacity + 1):
                    if s not in taken_seats:
                        allocated_seat_num = s
                        break
                SeatAllocation.objects.update_or_create(
                    bus_pass=bus_pass,
                    defaults={'bus': assigned_bus, 'seat_number': allocated_seat_num, 'status': 'Allocated'}
                )

        bus_pass.save()
        messages.success(request, f"Route and allocation updated for Pass #{bus_pass.pass_number}.")
        if is_staff:
            return redirect('dashboard')
        return redirect('student_dashboard')

    routes = Route.objects.all()
    buses = Bus.objects.filter(status='Active')
    current_seat = getattr(bus_pass, 'seat_allocation', None)

    return render(request, 'transport/edit_pass_route.html', {
        'pass': bus_pass,
        'routes': routes,
        'buses': buses,
        'current_seat': current_seat,
        'is_staff': is_staff,
    })



# --- FEE PAYMENT & RECEIPT ---

@login_required
def pay_fee(request, pass_id):
    bus_pass = get_object_or_404(BusPass, id=pass_id)
    student = getattr(request.user, 'student_profile', None)

    if not staff_required(request.user) and (not student or bus_pass.student != student):
        messages.error(request, "Unauthorized payment access.")
        return redirect('student_dashboard')

    if bus_pass.fee_paid:
        messages.info(request, "Fee for this bus pass has already been paid.")
        return redirect('view_receipt', pass_id=bus_pass.id)

    amount = bus_pass.route.fare_amount

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method', 'UPI')
        custom_utr = request.POST.get('utr_number', '').strip()
        
        tx_id = custom_utr if custom_utr else f"PHONEPE-{uuid.uuid4().hex[:10].upper()}"

        payment = FeePayment.objects.create(
            bus_pass=bus_pass,
            amount=amount,
            payment_method=payment_method,
            transaction_id=tx_id,
            status='Success'
        )

        bus_pass.fee_paid = True
        bus_pass.save()

        messages.success(request, f"Payment verified & completed! Reference UTR: {tx_id}")
        return redirect('view_receipt', pass_id=bus_pass.id)
    else:
        form = FeePaymentForm()

    return render(request, 'transport/fee_payment.html', {
        'form': form,
        'pass': bus_pass,
        'amount': amount,
    })


@login_required
def view_receipt(request, pass_id):
    bus_pass = get_object_or_404(BusPass, id=pass_id)
    student = getattr(request.user, 'student_profile', None)

    if not staff_required(request.user) and (not student or bus_pass.student != student):
        messages.error(request, "Unauthorized access.")
        return redirect('student_dashboard')

    payment = bus_pass.payments.order_by('-id').first()

    return render(request, 'transport/receipt.html', {
        'pass': bus_pass,
        'payment': payment,
    })


# --- REPORTS & ANALYTICS ---

@login_required
def reports_view(request):
    if not staff_required(request.user):
        return redirect('student_dashboard')

    buses = Bus.objects.prefetch_related('allocations', 'drivers').all()
    routes = Route.objects.prefetch_related('passes', 'buses').all()
    drivers = Driver.objects.select_related('assigned_bus').all()
    passes = BusPass.objects.select_related('student__user', 'route', 'bus').all()
    payments = FeePayment.objects.select_related('bus_pass__student__user').all()

    total_revenue = sum(p.amount for p in payments)

    context = {
        'buses': buses,
        'routes': routes,
        'drivers': drivers,
        'passes': passes,
        'payments': payments,
        'total_revenue': total_revenue,
    }
    return render(request, 'transport/reports.html', context)


@login_required
def export_reports_csv(request):
    if not staff_required(request.user):
        return redirect('student_dashboard')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="bus_management_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Pass Number', 'Student Name', 'College ID', 'Route Name', 'Boarding Point', 'Bus Number', 'Seat Number', 'Status', 'Fee Paid', 'Issue Date', 'Expire Date'])

    passes = BusPass.objects.select_related('student__user', 'route', 'bus', 'seat_allocation').all()
    for p in passes:
        seat_no = p.seat_allocation.seat_number if hasattr(p, 'seat_allocation') else 'N/A'
        bus_reg = p.bus.registration_number if p.bus else 'Unassigned'
        writer.writerow([
            p.pass_number,
            p.student.user.get_full_name() or p.student.user.username,
            p.student.college_id,
            p.route.name,
            p.student.boarding_point,
            bus_reg,
            seat_no,
            p.status,
            'Yes' if p.fee_paid else 'No',
            p.issue_date,
            p.expire_date,
        ])

    return response
