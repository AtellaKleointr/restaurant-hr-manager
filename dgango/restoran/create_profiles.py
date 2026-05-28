# create_profiles.py
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'restoran.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import Profile


def create_profiles():
    """Создает профили для всех пользователей, у которых их нет"""

    users = User.objects.all()
    created_count = 0

    print("=" * 50)
    print("СОЗДАНИЕ ПРОФИЛЕЙ ДЛЯ ПОЛЬЗОВАТЕЛЕЙ")
    print("=" * 50)

    for user in users:
        if not hasattr(user, 'profile'):
            Profile.objects.create(user=user)
            print(f"✅ Создан профиль для: {user.username}")
            created_count += 1
        else:
            print(f"ℹ️ Профиль уже существует: {user.username}")

    print("=" * 50)
    print(f"Создано профилей: {created_count}")
    print(f"Всего пользователей: {users.count()}")
    print("=" * 50)


if __name__ == '__main__':
    create_profiles()