# restoran1/forms.py
from django import forms
from django.core.validators import RegexValidator, MinLengthValidator, MaxLengthValidator
from .models import employee, Profession, status, UploadFiles


class EmployeeForm(forms.ModelForm):
    """Форма для добавления сотрудника с валидацией"""

    # Поле имени с валидацией
    name = forms.CharField(
        max_length=50,
        min_length=2,
        label="Имя",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите имя',
            'autofocus': 'autofocus'
        }),
        error_messages={
            'min_length': 'Имя слишком короткое (минимум 2 символа)',
            'max_length': 'Имя слишком длинное (максимум 50 символов)',
            'required': 'Поле "Имя" обязательно для заполнения',
        }
    )

    # Поле фамилии с валидацией
    surname = forms.CharField(
        max_length=50,
        min_length=2,
        label="Фамилия",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Введите фамилию'
        }),
        error_messages={
            'min_length': 'Фамилия слишком короткая (минимум 2 символа)',
            'max_length': 'Фамилия слишком длинная (максимум 50 символов)',
            'required': 'Поле "Фамилия" обязательно для заполнения',
        }
    )

    # Поле аватар (с валидацией длины)
    avatar = forms.CharField(
        max_length=3,
        min_length=2,
        required=False,
        label="Аватар",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'ИИ'
        }),
        error_messages={
            'min_length': 'Аватар должен содержать 2-3 буквы',
            'max_length': 'Аватар должен содержать 2-3 буквы',
        }
    )

    # Поле должности с валидацией
    job_title = forms.CharField(
        max_length=100,
        min_length=2,
        label="Должность",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Например: Повар, Официант, Бармен'
        }),
        error_messages={
            'min_length': 'Должность слишком короткая (минимум 2 символа)',
            'max_length': 'Должность слишком длинная (максимум 100 символов)',
            'required': 'Поле "Должность" обязательно для заполнения',
        }
    )

    phone_regex = RegexValidator(
        regex=r'^\+7 \(\d{3}\) \d{3}-\d{2}-\d{2}$',
        message='Телефон должен быть в формате: +7 (999) 123-45-67'
    )

    # Поле телефона с валидацией
    contact = forms.CharField(
        max_length=20,
        required=False,
        label="Телефон",
        validators=[phone_regex],
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+7 (999) 123-45-67',
            'id': 'phone-input'
        }),
        help_text='Формат: +7 (999) 123-45-67',
        error_messages={
            'invalid': 'Введите телефон в формате: +7 (999) 123-45-67',
        }
    )

    # Поле email с валидацией
    email = forms.EmailField(
        required=False,
        label="Email",
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'email@example.com'
        }),
        error_messages={
            'invalid': 'Введите корректный email адрес',
        }
    )

    # Поле количества смен (числовая валидация)
    change = forms.IntegerField(
        required=False,
        label="Количество смен",
        min_value=0,
        max_value=365,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '0'
        }),
        error_messages={
            'min_value': 'Количество смен не может быть отрицательным',
            'max_value': 'Количество смен не может превышать 365',
            'invalid': 'Введите целое число',
        }
    )

    # Поле посещаемости с валидацией формата
    attendance = forms.CharField(
        required=False,
        label="Посещаемость",
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '98%'
        }),
        error_messages={
            'max_length': 'Слишком длинное значение',
        }
    )

    # Дополнительный валидатор для посещаемости
    def clean_attendance(self):
        attendance = self.cleaned_data.get('attendance')
        if attendance:
            if not attendance.endswith('%'):
                raise forms.ValidationError('Посещаемость должна заканчиваться символом %')
            try:
                value = int(attendance.replace('%', ''))
                if value < 0 or value > 100:
                    raise forms.ValidationError('Посещаемость должна быть в диапазоне 0-100%')
            except ValueError:
                raise forms.ValidationError('Введите корректное число (например: 98%)')
        return attendance

    # Валидация имени (только буквы)
    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name and not name.replace(' ', '').isalpha():
            raise forms.ValidationError('Имя должно содержать только буквы')
        return name

    # Валидация фамилии (только буквы)
    def clean_surname(self):
        surname = self.cleaned_data.get('surname')
        if surname and not surname.replace(' ', '').isalpha():
            raise forms.ValidationError('Фамилия должна содержать только буквы')
        return surname

    class Meta:
        model = employee
        fields = ['name', 'surname', 'avatar', 'job_title', 'contact', 'email', 'change', 'attendance', 'stat',
                  'professions']
        widgets = {
            'stat': forms.Select(attrs={'class': 'form-control'}),
            'professions': forms.SelectMultiple(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Добавляем пустое значение для статуса
        self.fields['stat'].empty_label = "Не выбран"

        # Делаем поля необязательными (уже указано выше, но оставим для совместимости)
        self.fields['avatar'].required = False
        self.fields['contact'].required = False
        self.fields['email'].required = False
        self.fields['change'].required = False
        self.fields['attendance'].required = False


class UploadFileForm(forms.ModelForm):
    """Форма для загрузки файлов"""

    class Meta:
        model = UploadFiles
        fields = ['file']
        widgets = {
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': 'image/*,application/pdf,.doc,.docx'
            })
        }
        labels = {
            'file': 'Выберите файл'
        }