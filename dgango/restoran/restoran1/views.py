import os
import json
from django.conf import settings
from django.db.models import Q
from django.http import HttpResponse, HttpResponseNotFound, Http404, request, JsonResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, permission_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import json
from django.utils.text import slugify
from django.views.decorators.csrf import csrf_exempt

from .forms import EmployeeForm, UploadFileForm
from .models import employee, status, Profession, UploadFiles


# Функция транслитерации
def transliterate(text):
    """Преобразует кириллицу в латиницу"""
    translit_dict = {
        'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'e',
        'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
        'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
        'ф': 'f', 'х': 'h', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'sch',
        'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
    }
    result = ''
    for char in text.lower():
        result += translit_dict.get(char, char if char.isalnum() else '-')
    return result


def index(request):
    uploaded_files = UploadFiles.objects.all().order_by('-id')

    context = {
        'yandex_map_api_key': settings.YANDEX_MAPS_API_KEY,
        'uploaded_files': uploaded_files,
    }
    return render(request, 'restoran1/index.html', context)

def get_map_key(request):
    return JsonResponse({'api_key': settings.YANDEX_MAPS_API_KEY})
def schedule(request):
    return render(request, 'restoran1/schedule.html')


def handle_uploaded_file(f):
    """Сохранение загруженного файла"""
    # Создаем папку uploads если её нет
    upload_dir = os.path.join(settings.BASE_DIR, 'uploads')
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)

    file_path = os.path.join(upload_dir, f.name)
    with open(file_path, 'wb+') as destination:
        for chunk in f.chunks():
            destination.write(chunk)
    return file_path

@login_required
def about(request):
    """Страница загрузки файлов"""

    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)

        if form.is_valid():
            # Сохраняем файл
            upload = form.save()
            messages.success(request, f'Файл "{upload.file.name}" успешно загружен!')
            return redirect('about')
        else:
            messages.error(request, 'Ошибка при загрузке файла')
    else:
        form = UploadFileForm()

    return render(request, 'restoran1/about.html', {'form': form})
def emp_post(request, slug):
    post = get_object_or_404(employee, slug=slug)
    data = {
        'post': post,
        'avatar': post.avatar,
        'name': post.name,
        'surname': post.surname,
        'job_title': post.job_title,
        'contact': post.contact,
        'email': post.email,
        'change': post.change,
        'attendance': post.attendance,

    }
    return render(request, 'restoran1/emp_post.html',data)
def employees(request):
    employees_list = employee.objects.all()
    total_employees = employee.objects.count()

    # Получаем все статусы для меню
    all_statuses = status.objects.all()

    # Получаем выбранный статус из GET-параметра
    selected_status = request.GET.get('status', '')

    # Базовый queryset
    employees_list = employee.objects.all()

    # Фильтрация по статусу
    if selected_status:
        employees_list = employee.objects.filter_by_status(selected_status)

    query = request.GET.get('q', '')
    if query:
        employees_list = employee.objects.search(query)

    status_stats = employee.objects.get_status_counts()

    # Общая статистика
    total_employees = employee.objects.count()

    # Средняя посещаемость
    avg_attendance = 0
    attendance_values = []
    for emp in employee.objects.all():
        if emp.attendance:
            val = emp.attendance.replace('%', '')
            try:
                attendance_values.append(int(val))
            except:
                pass

    if attendance_values:
        avg_attendance = sum(attendance_values) // len(attendance_values)

    context = {
        'employees': employees_list,
        'total_employees': total_employees,
        'avg_attendance': avg_attendance,
    }

    return render(request, 'restoran1/employees.html', context)


def show_profession_employeelist(request, prof_slug):
    """Отображение списка сотрудников по выбранной профессии (тегу)"""
    profession = get_object_or_404(Profession, slug=prof_slug)
    employees_list = profession.employees.all()

    context = {
        'employees': employees_list,
        'profession': profession,
        'title': f'Профессия: {profession.name}',
        'total_employees': employees_list.count(),
    }
    return render(request, 'restoran1/profession_list.html', context)

@login_required
@permission_required('restoran1.add_employee', raise_exception=True)
def addemp(request):
    """Добавление нового сотрудника"""

    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            emp = form.save(commit=False)

            # Создаем slug из транслитерированных имени и фамилии
            name_latin = transliterate(emp.name)
            surname_latin = transliterate(emp.surname)
            base_slug = slugify(f"{name_latin}-{surname_latin}")

            # Проверяем уникальность slug
            slug = base_slug
            counter = 1
            while employee.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1

            emp.slug = slug
            emp.save()
            form.save_m2m()  # Сохраняем связи ManyToMany

            messages.success(request, f'Сотрудник {emp.name} {emp.surname} успешно добавлен!')
            return redirect('employees')
        else:
            messages.error(request, 'Ошибка при добавлении сотрудника. Проверьте введенные данные.')
    else:
        form = EmployeeForm()

    context = {
        'form': form,
        'title': 'Добавление сотрудника',
    }
    return render(request, 'restoran1/addemp.html', context)

def page_not_found(request, exception):
    return HttpResponseNotFound('<h1>Страница не найдена</h1>')


def employee_manage(request, id):
    """Страница управления сотрудником"""
    emp = get_object_or_404(employee, id=id)
    return render(request, 'restoran1/employee_list_manage.html', {'employee': emp})


@permission_required('restoran1.can_change_status', raise_exception=True)
def change_employee_status(request, id):
    """Изменение статуса сотрудника"""
    if request.method == 'POST':
        status_id = request.POST.get('status_id')
        emp = get_object_or_404(employee, id=id)
        new_status = get_object_or_404(status, id=status_id)
        emp.stat = new_status
        emp.save()
        messages.success(request, f'Статус сотрудника {emp.name} {emp.surname} изменен на "{new_status.name}"')
        return redirect('employee_manage', id=id)
    return redirect('employees')


@permission_required('restoran1.can_delete_employee', raise_exception=True)
def delete_employee(request, id):
    """Удаление сотрудника"""
    if request.method == 'POST':
        emp = get_object_or_404(employee, id=id)
        name = f"{emp.name} {emp.surname}"
        emp.delete()
        messages.success(request, f'Сотрудник {name} успешно удален!')
        return redirect('employees')
    return redirect('employees')


@permission_required('restoran1.can_change_status', raise_exception=True)
def employee_list_manage(request):
    """Список сотрудников для управления"""
    employees_list = employee.objects.all()

    search_query = request.GET.get('q', '')
    if search_query:
        employees_list = employees_list.filter(
            Q(name__icontains=search_query) | Q(surname__icontains=search_query)
        )

    context = {
        'employees': employees_list,
        'search_query': search_query,
    }
    return render(request, 'restoran1/employee_list_manage.html', context)
