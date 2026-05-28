from django.urls import path, re_path, register_converter
from . import views
from . import converters
from django.conf import settings
from django.conf.urls.static import static

register_converter(converters.FourDigitYearConverter,"year4")

urlpatterns = [
    path('', views.index, name='home'),
    path('employee/<int:id>/manage/', views.employee_manage, name='employee_manage'),
    path('employee/<int:id>/change-status/', views.change_employee_status, name='change_employee_status'),
    path('employee/<int:id>/delete/', views.delete_employee, name='delete_employee'),
    path('employee/manage/', views.employee_list_manage, name='employee_list_manage'),
    path('employees/<slug:slug>/', views.emp_post, name='emp'),
    path('employees/', views.employees, name='employees'),
    path('addemp/', views.addemp, name='addemp'),
    path('about/', views.about, name='about'),
    path('get-map-key/', views.get_map_key, name='get_map_key'),
    path('schedule/', views.schedule, name='schedule'),
    path('profession/<slug:prof_slug>/', views.show_profession_employeelist, name='profession'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)