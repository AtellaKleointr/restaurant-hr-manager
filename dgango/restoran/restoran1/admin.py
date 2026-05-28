# restoran1/admin.py
from django.contrib import admin, messages
from django.utils.html import format_html

from .models import employee, Profession, status, identufy

class StatusFilter(admin.SimpleListFilter):
    title = 'Статус сотрудника'
    parameter_name = 'stat'

    def lookups(self, request, model_admin):
        """Автоматически берет статусы из базы данных"""
        return [(str(s.id), s.name) for s in status.objects.all()]

    def queryset(self, request, queryset):
        """Фильтрация по выбранному статусу"""
        if self.value():
            return queryset.filter(stat_id=self.value())
        return queryset



# Регистрация модели employee
@admin.register(employee)
class EmployeeAdmin(admin.ModelAdmin):
    ##fields = ['id', 'name', 'surname', 'job_title', 'change', 'attendance','stat']
    exclude = ['ident']
    list_display = ('id', 'name', 'surname', 'job_title', 'change', 'attendance')
    list_display_links = ('id', 'name')
    list_filter = (StatusFilter, 'job_title')
    search_fields = ('name', 'surname', 'email')
    ##filter_vertical = ['stat']
    prepopulated_fields = {'slug': ('name', 'surname')}
    ordering = ['id']
    actions = ['increase_shifts', 'decrease_shifts', 'reset_shifts']

    def brief_info(self, obj):
        """Краткая информация о сотруднике"""
        return f"Описание: {len(obj.contact)} символов"

    brief_info.short_description = "Инфо"
    save_on_top = True

    @admin.action(description="Увеличить количество смен на +1")
    def increase_shifts(self, request, queryset):
        count = 0
        for emp in queryset:
            if emp.change is None:
                emp.change = 0
            emp.change += 1
            emp.save()
            count += 1
        self.message_user(request, f"{count} сотрудникам увеличено количество смен на +1!", messages.SUCCESS)

    @admin.action(description="Уменьшить количество смен на -1")
    def decrease_shifts(self, request, queryset):
        count = 0
        for emp in queryset:
            if emp.change is None:
                emp.change = 0
            if emp.change > 0:
                emp.change -= 1
            emp.save()
            count += 1
        self.message_user(request, f"{count} сотрудникам уменьшено количество смен на -1!", messages.WARNING)
    @admin.action(description="Обнулить количество смен выбранным сотрудникам")
    def reset_shifts(self, request, queryset):
        count = queryset.update(change=0)
        self.message_user(request, f"{count} сотрудникам обнулено количество смен!", messages.WARNING)
# Регистрация модели Profession
@admin.register(Profession)
class ProfessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


# Регистрация модели status
@admin.register(status)
class StatusAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    list_editable = ('name',)


# Регистрация модели identufy
@admin.register(identufy)
class IdentufyAdmin(admin.ModelAdmin):
    list_display = ('id', 'identuf')


# restoran1/admin.py
from django.contrib import admin
from .models import employee, Profession, status, UploadFiles


@admin.register(UploadFiles)
class UploadFilesAdmin(admin.ModelAdmin):
    list_display = ('id', 'image_preview', 'file_name', 'file_size')
    list_display_links = ('id', 'file_name')
    readonly_fields = ('image_preview',)

    def image_preview(self, obj):
        """Показывает миниатюру изображения в админке"""
        if obj and obj.file:
            file_url = obj.file.url
            file_name = obj.file.name.lower()

            # Проверяем, является ли файл изображением
            if file_name.endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp')):
                return format_html(
                    '<img src="{}" style="width: 80px; height: 80px; object-fit: cover; border-radius: 8px;" />',
                    file_url
                )
            else:
                return format_html('<span style="font-size: 40px;">📄</span>')
        return "-"

    image_preview.short_description = 'Превью'

    def file_name(self, obj):
        """Возвращает имя файла"""
        if obj and obj.file:
            return obj.file.name.split('/')[-1]
        return '-'

    file_name.short_description = 'Имя файла'

    def file_size(self, obj):
        """Возвращает размер файла"""
        if obj and obj.file and obj.file.size:
            size_kb = obj.file.size / 1024
            if size_kb < 1024:
                return f"{size_kb:.1f} KB"
            else:
                return f"{size_kb / 1024:.1f} MB"
        return '-'

    file_size.short_description = 'Размер'



