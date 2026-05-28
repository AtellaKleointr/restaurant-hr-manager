from django.db import models
from django.urls import reverse


# Create your models here.
class EmployeeManager(models.Manager):
    """Менеджер для поиска сотрудников по имени или фамилии"""

    def search(self, query):
        """Поиск сотрудников по имени или фамилии"""
        from django.db.models import Q
        if query:
            return self.filter(
                Q(name__icontains=query) | Q(surname__icontains=query)
            )
        return self.all()

    def filter_by_status(self, status_id):
        """Фильтрация сотрудников по статусу"""
        if status_id:
            return self.filter(stat_id=status_id)
        return self.all()

    def get_status_counts(self):
        """Получить количество сотрудников по каждому статусу"""
        from .models import status
        result = []
        for stat in status.objects.all():
            count = self.filter(stat=stat).count()
            result.append({
                'id': stat.id,
                'name': stat.name,
                'count': count
            })
        return result


class employee(models.Model):
    name = models.CharField(max_length=255, verbose_name="Имя")
    surname = models.CharField(max_length=255, verbose_name="Фамилия")
    avatar = models.CharField(max_length=3, default='', verbose_name="Аватар")
    slug = models.SlugField(max_length=255, unique=True, verbose_name="Слаг")
    job_title = models.CharField(max_length=255, verbose_name="Профессия")
    contact = models.TextField(blank=True, verbose_name="Телефон")
    email = models.EmailField(blank=True, verbose_name="Почта")
    change = models.IntegerField(blank=True, verbose_name="Смены")
    attendance = models.TextField(blank=True, verbose_name="Посещаемость")
    stat = models.ForeignKey('status', on_delete=models.PROTECT, null=True, related_name='st', verbose_name="Статус")
    professions = models.ManyToManyField('Profession', blank=True, related_name='employees', verbose_name='Профессии')
    indet = models.OneToOneField('identufy', on_delete=models.SET_NULL, null=True, blank=True, related_name='ide', verbose_name="Ключ")

    objects = EmployeeManager()
    def __str__(self):
        return f"{self.name} {self.surname} - {self.job_title}"

    def get_absolute_url(self):
        return reverse('emp', kwargs={'slug': self.slug})


    class Meta:
        verbose_name = 'Сотрудники'
        verbose_name_plural = 'Сотрудники'
        permissions = [
            ('can_change_status', 'Может изменять статус сотрудника'),
            ('can_delete_employee', 'Может удалять сотрудников'),
        ]
class status(models.Model):
    name = models.CharField(max_length=100, db_index=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = 'Статус'
        verbose_name_plural = 'Статус'


class Profession(models.Model):
    """Модель для профессий/должностей (теги)"""
    name = models.CharField(max_length=100, db_index=True, verbose_name='Профессия')
    slug = models.SlugField(max_length=255, unique=True, db_index=True, verbose_name='URL')

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        """Возвращает URL для списка сотрудников по профессии"""
        return reverse('profession', kwargs={'prof_slug': self.slug})

    class Meta:
        verbose_name = 'Профессия'
        verbose_name_plural = 'Профессии'
        ordering = ['name']


class identufy(models.Model):
    identuf = models.IntegerField(null=True)

    def __str__(self):
        return f"ID {self.identuf}"

    class Meta:
        verbose_name = 'Ключ'
        verbose_name_plural = 'Ключ'

class UploadFiles(models.Model):
    file = models.FileField(upload_to='uploads_model')