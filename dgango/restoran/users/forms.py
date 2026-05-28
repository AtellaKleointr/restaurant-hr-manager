from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm, PasswordChangeForm, UserChangeForm
from django.contrib.auth.models import User


class LoginUserForm(AuthenticationForm):
    username = forms.CharField(
        label='Логин',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите логин'})
    )
    password = forms.CharField(
        label='Пароль',
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Введите пароль'})
    )

    class Meta:
        model = get_user_model()
        fields = ['username', 'password']


class RegisterForm(UserCreationForm):
    """Форма регистрации пользователя"""

    email = forms.EmailField(
        label='Email',
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def clean_password2(self):
        """Проверка совпадения паролей"""
        cd = self.cleaned_data
        # ИСПРАВЛЕНО: password1 вместо password
        if cd['password1'] != cd['password2']:
            raise forms.ValidationError("Пароли не совпадают!")
        return cd['password2']

    def clean_email(self):
        """Проверка уникальности email"""
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Такой E-mail уже существует!")
        return email

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Имя пользователя'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Пароль'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Подтверждение пароля'})
        self.fields['email'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Email'})
        self.fields['username'].help_text = ''
        self.fields['password1'].help_text = ''
        self.fields['password2'].help_text = ''


class ProfileUserForm(UserChangeForm):
    """Форма для редактирования профиля"""

    username = forms.CharField(disabled=True, label='Логин')
    email = forms.CharField(disabled=True, label='E-mail')

    photo = forms.ImageField(
        label='Фотография',
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-input'})
    )

    date_birth = forms.DateField(
        label='Дата рождения',
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-input', 'type': 'date'})
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-input'}),
            'last_name': forms.TextInput(attrs={'class': 'form-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Заполняем поля существующими данными из профиля
        if self.instance and hasattr(self.instance, 'profile'):
            profile = self.instance.profile
            self.fields['photo'].initial = profile.photo
            self.fields['date_birth'].initial = profile.date_birth

            # Добавляем отображение текущей даты в правильном формате
            if profile.date_birth:
                self.fields['date_birth'].widget.attrs['value'] = profile.date_birth.strftime('%Y-%m-%d')

    def save(self, commit=True):
        user = super().save(commit=commit)

        if commit and hasattr(user, 'profile'):
            profile = user.profile

            # Сохраняем фото
            if self.cleaned_data.get('photo'):
                profile.photo = self.cleaned_data['photo']

            # Сохраняем дату рождения
            if self.cleaned_data.get('date_birth'):
                profile.date_birth = self.cleaned_data['date_birth']

            profile.save()

        return user


class UserPasswordChangeForm(PasswordChangeForm):
    old_password = forms.CharField(
        label="Старый пароль",
        widget=forms.PasswordInput(attrs={'class': 'form-input'})
    )
    new_password1 = forms.CharField(
        label="Новый пароль",
        widget=forms.PasswordInput(attrs={'class': 'form-input'})
    )
    new_password2 = forms.CharField(
        label="Подтверждение пароля",
        widget=forms.PasswordInput(attrs={'class': 'form-input'})
    )

    class Meta:
        model = User
        fields = ('old_password', 'new_password1', 'new_password2')

