from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.user_login, name='login'),
    path('signup/', views.user_signup, name='signup'),
    path('logout/', views.user_logout, name='logout'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('student-dashboard/', views.student_dashboard, name='student_dashboard'),

    # Routes
    path('routes/', views.route_list, name='route_list'),
    path('routes/create/', views.route_create, name='route_create'),
    path('routes/<int:route_id>/edit/', views.route_edit, name='route_edit'),
    path('routes/<int:route_id>/delete/', views.route_delete, name='route_delete'),

    # Buses
    path('buses/', views.bus_list, name='bus_list'),
    path('buses/create/', views.bus_create, name='bus_create'),
    path('buses/<int:bus_id>/edit/', views.bus_edit, name='bus_edit'),
    path('buses/<int:bus_id>/delete/', views.bus_delete, name='bus_delete'),
    path('buses/<int:bus_id>/seat-map/', views.bus_seat_map, name='bus_seat_map'),

    # Drivers
    path('drivers/', views.driver_list, name='driver_list'),
    path('drivers/create/', views.driver_create, name='driver_create'),
    path('drivers/<int:driver_id>/edit/', views.driver_edit, name='driver_edit'),
    path('drivers/<int:driver_id>/delete/', views.driver_delete, name='driver_delete'),

    # Students
    path('students/', views.student_list, name='student_list'),

    # Passes & Fees
    path('pass/apply/', views.apply_pass, name='apply_pass'),
    path('pass/<int:pass_id>/approve/', views.approve_pass, name='approve_pass'),
    path('pass/<int:pass_id>/reject/', views.reject_pass, name='reject_pass'),
    path('pass/<int:pass_id>/renew/', views.renew_pass, name='renew_pass'),
    path('pass/<int:pass_id>/edit-route/', views.edit_pass_route, name='edit_pass_route'),
    path('pass/<int:pass_id>/print/', views.print_pass, name='print_pass'),
    path('pass/<int:pass_id>/delete/', views.delete_pass, name='delete_pass'),
    path('students/<int:student_id>/delete/', views.delete_student, name='delete_student'),
    path('pass/<int:pass_id>/pay/', views.pay_fee, name='pay_fee'),
    path('pass/<int:pass_id>/receipt/', views.view_receipt, name='view_receipt'),

    # Reports & Exports
    path('reports/', views.reports_view, name='reports'),
    path('reports/export-csv/', views.export_reports_csv, name='export_reports_csv'),
]
