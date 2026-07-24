import uuid
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from transport.models import Bus, Route, Driver, Student, BusPass, SeatAllocation, FeePayment


class Command(BaseCommand):
    help = 'Seeds initial realistic demo data for College Bus Management System'

    def handle(self, *args, **options):
        self.stdout.write('Seeding initial system data...')

        # 1. Admin User
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@mits.edu',
                'first_name': 'Transport',
                'last_name': 'Administrator',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created or not admin_user.check_password('admin123'):
            admin_user.set_password('admin123')
            admin_user.save()

        # 2. Student User 1
        stu_user1, created = User.objects.get_or_create(
            username='student',
            defaults={
                'email': 'alex.student@mits.edu',
                'first_name': 'Alex',
                'last_name': 'Morgan',
            }
        )
        if created or not stu_user1.check_password('student123'):
            stu_user1.set_password('student123')
            stu_user1.save()

        student_prof1, _ = Student.objects.get_or_create(
            user=stu_user1,
            defaults={
                'college_id': 'STU-2026-001',
                'department': 'Computer Science & Engineering',
                'year_of_study': '3rd Year',
                'phone': '+91 9876501234',
                'boarding_point': 'Central Market Circle',
                'emergency_contact': '+91 9811122233',
            }
        )

        # 3. Student User 2
        stu_user2, created = User.objects.get_or_create(
            username='john_doe',
            defaults={
                'email': 'john.doe@mits.edu',
                'first_name': 'John',
                'last_name': 'Doe',
            }
        )
        if created or not stu_user2.check_password('student123'):
            stu_user2.set_password('student123')
            stu_user2.save()

        student_prof2, _ = Student.objects.get_or_create(
            user=stu_user2,
            defaults={
                'college_id': 'STU-2026-002',
                'department': 'Information Technology',
                'year_of_study': '2nd Year',
                'phone': '+91 9876509988',
                'boarding_point': 'Railway Station Gate A',
                'emergency_contact': '+91 9833344455',
            }
        )

        # 4. Routes
        r1, _ = Route.objects.get_or_create(
            name='Central City Express',
            defaults={
                'source': 'City Main Bus Station',
                'destination': 'Campus Main Gate',
                'stops': 'Market Circle, Metro Station, North Flyover',
                'distance': 18.50,
                'timing': '07:15 AM Pickup - 05:30 PM Drop',
                'fare_amount': 4500.00,
            }
        )

        r2, _ = Route.objects.get_or_create(
            name='Tech Park Line',
            defaults={
                'source': 'Railway Station Terminal',
                'destination': 'Campus Tech Block',
                'stops': 'Clock Tower, South Hub, Ring Road',
                'distance': 24.00,
                'timing': '07:00 AM Pickup - 05:45 PM Drop',
                'fare_amount': 5500.00,
            }
        )

        r3, _ = Route.objects.get_or_create(
            name='North Suburbs Shuttle',
            defaults={
                'source': 'Green Park Complex',
                'destination': 'Campus Science Block',
                'stops': 'City Mall Cross, Blue Star Junction',
                'distance': 15.00,
                'timing': '07:30 AM Pickup - 05:15 PM Drop',
                'fare_amount': 4000.00,
            }
        )

        # 5. Buses
        b1, _ = Bus.objects.get_or_create(
            registration_number='KA-01-EQ-9821',
            defaults={
                'capacity': 40,
                'bus_type': 'Deluxe AC',
                'status': 'Active',
                'assigned_route': r1,
            }
        )

        b2, _ = Bus.objects.get_or_create(
            registration_number='KA-01-EQ-4420',
            defaults={
                'capacity': 50,
                'bus_type': 'Standard Non-AC',
                'status': 'Active',
                'assigned_route': r2,
            }
        )

        b3, _ = Bus.objects.get_or_create(
            registration_number='KA-01-EQ-1109',
            defaults={
                'capacity': 30,
                'bus_type': 'Mini Express',
                'status': 'Active',
                'assigned_route': r3,
            }
        )

        # 6. Drivers
        Driver.objects.get_or_create(
            license_number='DL-1420110012345',
            defaults={
                'name': 'Ramesh Kumar',
                'phone': '+91 9876543210',
                'experience_years': 9,
                'assigned_bus': b1,
            }
        )

        Driver.objects.get_or_create(
            license_number='DL-1420110056789',
            defaults={
                'name': 'Suresh Singh',
                'phone': '+91 9876543211',
                'experience_years': 12,
                'assigned_bus': b2,
            }
        )

        # 7. Bus Pass & Seat Allocation for Student 1
        pass1, pass1_created = BusPass.objects.get_or_create(
            student=student_prof1,
            route=r1,
            defaults={
                'pass_number': 'BP-EXPRESS01',
                'bus': b1,
                'expire_date': timezone.now().date() + timedelta(days=180),
                'status': 'Approved',
                'fee_paid': True,
            }
        )

        if pass1_created:
            SeatAllocation.objects.get_or_create(
                bus_pass=pass1,
                defaults={
                    'bus': b1,
                    'seat_number': 5,
                    'status': 'Allocated',
                }
            )

            FeePayment.objects.get_or_create(
                bus_pass=pass1,
                defaults={
                    'amount': r1.fare_amount,
                    'payment_method': 'UPI',
                    'transaction_id': 'TXN-SEED99812',
                    'status': 'Success',
                }
            )

        # 8. Pending Bus Pass for Student 2
        BusPass.objects.get_or_create(
            student=student_prof2,
            route=r2,
            defaults={
                'pass_number': 'BP-TECHPARK02',
                'expire_date': timezone.now().date() + timedelta(days=180),
                'status': 'Pending',
                'fee_paid': False,
            }
        )

        self.stdout.write(self.style.SUCCESS('Successfully seeded database with admin, students, buses, routes, drivers, and passes!'))
