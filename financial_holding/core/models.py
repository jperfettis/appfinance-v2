"""
Definición de los modelos para la aplicación 'core'.
"""
from django.db import models
from django.contrib.auth.models import User

# Modelo del Holding Financiero
class Holding(models.Model):
    """Representa el holding financiero que contiene a las empresas."""
    name = models.CharField(max_length=200)
    description = models.TextField()

    def __str__(self):
        return self.name

# Modelo de la Empresa
class Company(models.Model):
    """Representa una empresa dentro del holding."""
    name = models.CharField(max_length=200)
    sector = models.CharField(max_length=100)
    holding = models.ForeignKey(Holding, on_delete=models.CASCADE, related_name='companies')
    
    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "companies"

# Modelo de Información de Acciones
class Stock(models.Model):
    """Almacena la información bursátil de una empresa."""
    ticker_symbol = models.CharField(max_length=10, unique=True)
    current_price = models.DecimalField(max_digits=10, decimal_places=2)
    company = models.OneToOneField(Company, on_delete=models.CASCADE, related_name='stock_info')
    
    def __str__(self):
        return self.ticker_symbol

# Modelo de Historial de Precios
class PriceHistory(models.Model):
    """Almacena el historial de precios para una acción específica."""
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='price_history')
    date = models.DateField()
    price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        # Esto asegura que no haya duplicados de precios para la misma acción en el mismo día.
        unique_together = ('stock', 'date')
        # Ordena los datos por fecha en orden ascendente por defecto.
        ordering = ['date']
        verbose_name_plural = "price history"

    def __str__(self):
        return f"{self.stock.ticker_symbol} - {self.date}"

# Modelo de Registro de Auditoría
class AuditLog(models.Model):
    """Registra eventos clave del sistema, como la carga de archivos CSV."""
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.JSONField(blank=True, null=True)

    def __str__(self):
        return f'{self.user.username} - {self.action} at {self.timestamp.strftime("%Y-%m-%d %H:%M:%S")}'

# Nuevo Modelo de Calificación de Riesgo
class Rating(models.Model):
    """Almacena la calificación de riesgo asignada a una empresa."""
    
    # ForeignKey a Company, ya que la calificación se aplica a una empresa
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='ratings')
    
    # Campo para almacenar la calificación (ej: AAA, AA, A, B, C)
    # Define las opciones de calificación para restringir la entrada
    RATING_CHOICES = [
        ('AAA', 'AAA (Más alta)'),
        ('AA', 'AA'),
        ('A', 'A'),
        ('B', 'B'),
        ('C', 'C (Más baja)'),
        ('NR', 'No Calificado'),
    ]
    score = models.CharField(max_length=3, choices=RATING_CHOICES, default='NR')
    
    date_of_rating = models.DateField()
    analyst_name = models.CharField(max_length=100)
    
    # Opcional: una breve justificación de la calificación
    justification = models.TextField(blank=True, null=True)

    def __str__(self):
        return f'{self.company.name} - {self.score} ({self.date_of_rating})'

    class Meta:
        verbose_name = "Calificación de Riesgo"
        verbose_name_plural = "Calificaciones de Riesgo"
        # Asegura que una empresa no pueda tener la misma calificación en el mismo día por el mismo analista
        unique_together = ('company', 'date_of_rating', 'analyst_name')