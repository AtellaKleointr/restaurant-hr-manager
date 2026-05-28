from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.views import LogoutView, PasswordChangeView, PasswordChangeDoneView, PasswordResetView, \
    PasswordResetDoneView, PasswordResetConfirmView, PasswordResetCompleteView
from django.urls import path, reverse_lazy
from . import views

app_name = "users"

urlpatterns = [
    path('login/', views.LoginUser.as_view(),name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),
    path('password-reset/', PasswordResetView.as_view(
        template_name ="users/password_reset_form.html",
        email_template_name="users/password_reset_email.html",
        subject_template_name='users/password_reset_subject.txt',
        success_url=reverse_lazy("users:password_reset_done"),
        ),
        name='password_reset'),
    path('password-reset/done/', PasswordResetDoneView.as_view(template_name =
        "users/password_reset_done.html"),
        name='password_reset_done'),
    path('reset/<uidb64>/<token>/', views.password_reset_confirm, name='password_reset_confirm'),
    path('password-reset/complete/', PasswordResetCompleteView.as_view(template_name="users/password_reset_complete.html"), name='password_reset_complete'),
    path('password-change/', views.UserPasswordChange.as_view(), name='password_change'),
    path('profile/<int:pk>/', views.ProfileUser.as_view(), name='profile')
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)