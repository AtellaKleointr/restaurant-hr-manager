# users/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import Profile


class ProfileInline(admin.StackedInline):
    """Встраиваем профиль в страницу пользователя"""
    model = Profile
    can_delete = False
    verbose_name_plural = 'Профиль'


class CustomUserAdmin(UserAdmin):
    """Кастомный администратор пользователя"""
    inlines = [ProfileInline]
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_photo_status')

    def get_photo_status(self, obj):
        if hasattr(obj, 'profile') and obj.profile.photo:
            return 'Есть фото ✅'
        return 'Нет фото ❌'

    get_photo_status.short_description = 'Фото'


# Перерегистрируем модель User
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)