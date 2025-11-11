from django.contrib import admin
from .models import Holding, Company, Stock

# Registra tus modelos aquí.
# Esto hace que sean visibles en el panel de administración de Django.

admin.site.register(Holding)
admin.site.register(Company)
admin.site.register(Stock)