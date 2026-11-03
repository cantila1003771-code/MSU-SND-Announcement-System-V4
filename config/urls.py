from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from announcements import views

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('login/', views.PersonnelLoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('', include('announcements.urls')),
]
