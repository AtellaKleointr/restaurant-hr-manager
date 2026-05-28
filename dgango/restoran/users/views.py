from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import permission_required
from django.contrib.auth.forms import AuthenticationForm, SetPasswordForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, redirect
from django.urls import reverse, reverse_lazy
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django.views.generic import UpdateView

from restoran1.models import employee
from users.forms import LoginUserForm, RegisterForm, ProfileUserForm, UserPasswordChangeForm


# Create your views here.
class LoginUser(LoginView):
    form_class = LoginUserForm
    template_name = 'users/login.html'
    extra_context = {'title': "Авторизация"}

    def form_invalid(self, form):
        """Вызывается при неправильном вводе логина или пароля"""
        messages.error(self.request, 'Неверное имя пользователя или пароль')
        return super().form_invalid(form)


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()  # ← СОХРАНЯЕТ В БАЗУ ДАННЫХ
            messages.success(request, f'Пользователь {user.username} успешно зарегистрирован!')
            return redirect('users:login')
    else:
        form = RegisterForm()

    return render(request, 'users/register.html', {'form': form})

User = get_user_model()


class ProfileUser(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileUserForm
    template_name = 'users/profile.html'
    extra_context = {'title': 'Профиль пользователя'}

    def get_success_url(self):
        return reverse_lazy('users:profile', args=[self.request.user.pk])

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        # Сохраняем пользователя
        user = form.save()

        # Дополнительное сохранение профиля
        if 'photo' in self.request.FILES:
            user.profile.photo = self.request.FILES['photo']
        if 'date_birth' in self.request.POST and self.request.POST['date_birth']:
            user.profile.date_birth = self.request.POST['date_birth']

        user.profile.save()

        messages.success(self.request, 'Профиль успешно обновлен!')
        return redirect(self.get_success_url())

    def form_invalid(self, form):
        messages.error(self.request, 'Ошибка при обновлении профиля.')
        return super().form_invalid(form)


class UserPasswordChange(PasswordChangeView):
    form_class = UserPasswordChangeForm
    success_url = reverse_lazy('users:profile')  # ← перенаправление в профиль
    template_name = 'users/password_change_form.html'
    extra_context = {'title': 'Изменение пароля'}

    def get_success_url(self):
        return reverse_lazy('users:profile', kwargs={'pk': self.request.user.pk})


def password_reset_confirm(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if request.method == 'POST':
            form = SetPasswordForm(user, request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Пароль успешно изменен!')
                return redirect('users:login')
        else:
            form = SetPasswordForm(user)

        return render(request, 'users/password_reset_confirm.html', {'form': form})
    else:
        messages.error(request, 'Ссылка для сброса пароля недействительна или устарела.')
        return redirect('users:login')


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