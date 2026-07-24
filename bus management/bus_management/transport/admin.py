from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import Bus, Route, Driver, Student, BusPass, SeatAllocation, FeePayment


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('name', 'source', 'destination', 'distance', 'timing', 'fare_amount')
    search_fields = ('name', 'source', 'destination', 'stops')
    list_filter = ('source', 'destination')


@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ('registration_number', 'bus_type', 'capacity', 'status', 'assigned_route')
    search_fields = ('registration_number', 'bus_type')
    list_filter = ('bus_type', 'status', 'assigned_route')


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'license_number', 'experience_years', 'assigned_bus')
    search_fields = ('name', 'phone', 'license_number')
    list_filter = ('experience_years', 'assigned_bus')


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('college_id', 'get_student_name', 'department', 'year_of_study', 'phone', 'boarding_point', 'view_student_passes')
    search_fields = ('college_id', 'user__username', 'user__first_name', 'user__last_name', 'department', 'phone', 'boarding_point')
    list_filter = ('department', 'year_of_study')
    ordering = ('college_id',)

    @admin.display(description="Student Name")
    def get_student_name(self, obj):
        return obj.user.get_full_name() or obj.user.username

    @admin.display(description="Verify Pass Card")
    def view_student_passes(self, obj):
        passes = obj.passes.all()
        if passes.exists():
            links = []
            for p in passes:
                url = reverse('print_pass', args=[p.id])
                links.append(f'<a href="{url}" target="_blank" style="background:#0284c7; color:white; padding:4px 9px; border-radius:10px; text-decoration:none; font-weight:bold; font-size:11px; margin-right:4px;">🔍 {p.pass_number}</a>')
            return format_html(" ".join(links))
        return format_html('<span style="color:#94a3b8; font-size:11px;">No Active Pass</span>')


@admin.register(BusPass)
class BusPassAdmin(admin.ModelAdmin):
    list_display = ('pass_number', 'get_roll_number', 'get_student_name', 'get_department', 'get_year', 'route', 'bus', 'status', 'fee_paid', 'verify_pass_card')
    search_fields = ('pass_number', 'student__college_id', 'student__user__username', 'student__user__first_name', 'student__user__last_name')
    list_filter = ('status', 'fee_paid', 'route', 'student__department', 'issue_date')

    @admin.display(description="Roll Number")
    def get_roll_number(self, obj):
        return obj.student.college_id

    @admin.display(description="Student Name")
    def get_student_name(self, obj):
        return obj.student.user.get_full_name() or obj.student.user.username

    @admin.display(description="Department")
    def get_department(self, obj):
        return obj.student.department

    @admin.display(description="Year")
    def get_year(self, obj):
        return obj.student.year_of_study

    @admin.display(description="Verify Pass Card")
    def verify_pass_card(self, obj):
        url = reverse('print_pass', args=[obj.id])
        return format_html('<a href="{}" target="_blank" style="background:#0284c7; color:white; padding:4px 10px; border-radius:12px; text-decoration:none; font-weight:bold; font-size:11px;">🔍 View Pass Card</a>', url)


@admin.register(SeatAllocation)
class SeatAllocationAdmin(admin.ModelAdmin):
    list_display = ('bus_pass', 'get_student_name', 'get_roll_number', 'bus', 'seat_number', 'status', 'verify_pass_card')
    search_fields = ('bus_pass__pass_number', 'bus_pass__student__college_id', 'bus__registration_number', 'seat_number')
    list_filter = ('status', 'bus')

    @admin.display(description="Student Name")
    def get_student_name(self, obj):
        return obj.bus_pass.student.user.get_full_name() or obj.bus_pass.student.user.username

    @admin.display(description="Roll Number")
    def get_roll_number(self, obj):
        return obj.bus_pass.student.college_id

    @admin.display(description="Verify Pass Card")
    def verify_pass_card(self, obj):
        url = reverse('print_pass', args=[obj.bus_pass.id])
        return format_html('<a href="{}" target="_blank" style="background:#0284c7; color:white; padding:4px 10px; border-radius:12px; text-decoration:none; font-weight:bold; font-size:11px;">🔍 View Pass Card</a>', url)


@admin.register(FeePayment)
class FeePaymentAdmin(admin.ModelAdmin):
    list_display = ('transaction_id', 'get_student_name', 'get_roll_number', 'bus_pass', 'amount', 'payment_method', 'status', 'verify_pass_card')
    search_fields = ('transaction_id', 'bus_pass__pass_number', 'bus_pass__student__college_id')
    list_filter = ('payment_method', 'status', 'payment_date')

    @admin.display(description="Student Name")
    def get_student_name(self, obj):
        return obj.bus_pass.student.user.get_full_name() or obj.bus_pass.student.user.username

    @admin.display(description="Roll Number")
    def get_roll_number(self, obj):
        return obj.bus_pass.student.college_id

    @admin.display(description="Verify Pass Card")
    def verify_pass_card(self, obj):
        url = reverse('print_pass', args=[obj.bus_pass.id])
        return format_html('<a href="{}" target="_blank" style="background:#0284c7; color:white; padding:4px 10px; border-radius:12px; text-decoration:none; font-weight:bold; font-size:11px;">🔍 View Pass Card</a>', url)
