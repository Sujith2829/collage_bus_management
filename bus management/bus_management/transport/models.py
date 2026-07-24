from django.db import models
from django.contrib.auth.models import User
import uuid

class Route(models.Model):
    name = models.CharField(max_length=100)
    source = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    stops = models.TextField(blank=True, help_text="Comma separated list of stops")
    distance = models.DecimalField(max_digits=6, decimal_places=2, help_text="Distance in KM")
    timing = models.CharField(max_length=100, help_text="e.g. Morning 7:30 AM - Evening 5:00 PM")
    fare_amount = models.DecimalField(max_digits=8, decimal_places=2, default=5000.00)

    def __str__(self):
        return f"{self.name} ({self.source} -> {self.destination})"

class Bus(models.Model):
    BUS_TYPE_CHOICES = [
        ('Deluxe AC', 'Deluxe AC'),
        ('Standard Non-AC', 'Standard Non-AC'),
        ('Mini Express', 'Mini Express'),
    ]
    STATUS_CHOICES = [
        ('Active', 'Active'),
        ('Maintenance', 'Maintenance'),
        ('Out of Service', 'Out of Service'),
    ]
    registration_number = models.CharField(max_length=50, unique=True)
    capacity = models.PositiveIntegerField(default=40)
    bus_type = models.CharField(max_length=30, choices=BUS_TYPE_CHOICES, default='Standard Non-AC')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Active')
    assigned_route = models.ForeignKey(Route, null=True, blank=True, on_delete=models.SET_NULL, related_name='buses')

    def __str__(self):
        return f"{self.registration_number} ({self.bus_type})"

    @property
    def allocated_seats_count(self):
        return self.allocations.filter(status='Allocated').count()

    @property
    def available_seats_count(self):
        return max(0, self.capacity - self.allocated_seats_count)

class Driver(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, default='+91 9876543210')
    license_number = models.CharField(max_length=100, unique=True)
    experience_years = models.PositiveIntegerField()
    assigned_bus = models.ForeignKey(Bus, null=True, blank=True, on_delete=models.SET_NULL, related_name='drivers')

    def __str__(self):
        return self.name

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    college_id = models.CharField(max_length=50, unique=True)
    department = models.CharField(max_length=100, default='Computer Science & Engg')
    year_of_study = models.CharField(max_length=20, default='3rd Year')
    phone = models.CharField(max_length=20, blank=True, default='')
    boarding_point = models.CharField(max_length=100)
    emergency_contact = models.CharField(max_length=20, blank=True, default='')

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} ({self.college_id})"

class BusPass(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending Approval'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
        ('Expired', 'Expired'),
    ]
    pass_number = models.CharField(max_length=50, unique=True, blank=True)
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='passes')
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='passes')
    bus = models.ForeignKey(Bus, null=True, blank=True, on_delete=models.SET_NULL, related_name='passes')
    issue_date = models.DateField(auto_now_add=True)
    expire_date = models.DateField()
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending')
    fee_paid = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.pass_number:
            self.pass_number = f"BP-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.pass_number} - {self.student.user.username}"

class SeatAllocation(models.Model):
    STATUS_CHOICES = [
        ('Allocated', 'Allocated'),
        ('Waitlisted', 'Waitlisted'),
    ]
    bus_pass = models.OneToOneField(BusPass, on_delete=models.CASCADE, related_name='seat_allocation')
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='allocations')
    seat_number = models.PositiveIntegerField()
    allocated_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Allocated')

    def __str__(self):
        return f"Seat {self.seat_number} on Bus {self.bus.registration_number} ({self.bus_pass.student})"

class FeePayment(models.Model):
    METHOD_CHOICES = [
        ('UPI', 'UPI / GPay / PhonePe'),
        ('Card', 'Credit / Debit Card'),
        ('NetBanking', 'Internet Banking'),
    ]
    bus_pass = models.ForeignKey(BusPass, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    payment_date = models.DateTimeField(auto_now_add=True)
    payment_method = models.CharField(max_length=50, choices=METHOD_CHOICES, default='UPI')
    transaction_id = models.CharField(max_length=100, unique=True)
    status = models.CharField(max_length=20, default='Success')

    def __str__(self):
        return f"Payment #{self.transaction_id} - ₹{self.amount} ({self.status})"

