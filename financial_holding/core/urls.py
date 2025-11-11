"""
URL de la app 'core'
"""
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # Vista principal del dashboard
    path('', views.home, name='home'),
    
    # Vista para la carga de archivos CSV
    path('upload-csv/', views.upload_csv, name='upload_csv'),

    # Nueva vista para el ingreso de calificaciones
    path('ingresar-calificaciones/', views.ingresar_calificaciones_view, name='ingresar_calificaciones_view'),

    path('calificaciones/gestion/', views.gestion_calificaciones_view, name='gestion_calificaciones_view'),

    # Vistas de autenticación
    path('login/', views.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout_view'),
]