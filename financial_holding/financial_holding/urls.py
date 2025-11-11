from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Carga las URLs por defecto del panel de administración
    path('admin/', admin.site.urls),

    # Incluye las URLs de tu aplicación 'core' en la ruta raíz.
    path('', include('core.urls')),
]