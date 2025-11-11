from .models import Holding, Company, Stock
from django.db.models import Count

def get_dashboard_data(sector_filter=None):
    """
    Patrón Fachada para obtener todos los datos del dashboard.
    """
    try:
        nuam_holding = Holding.objects.get(name='NUAM Exchange')
        
        if sector_filter:
            companies = nuam_holding.companies.filter(sector=sector_filter).prefetch_related('stock_info')
        else:
            companies = nuam_holding.companies.all().prefetch_related('stock_info')
            
        sectors = nuam_holding.companies.values_list('sector', flat=True).distinct()
        
        # Obtener datos para el gráfico de pastel de sectores
        sector_data = nuam_holding.companies.values('sector').annotate(count=Count('sector'))
        sector_labels = [item['sector'] for item in sector_data]
        sector_counts = [item['count'] for item in sector_data]

        # Obtener datos para el gráfico de barras de precios
        price_labels = [company.name for company in companies]
        price_data = [company.stock_info.current_price for company in companies]

        context = {
            'holding': nuam_holding,
            'companies': companies,
            'sectors': sectors,
            'selected_sector': sector_filter,
            'sector_labels': sector_labels,
            'sector_counts': sector_counts,
            'price_labels': price_labels,
            'price_data': price_data,
        }
        return context
    except Holding.DoesNotExist:
        return {'message': 'No hay holdings registrados en la base de datos.'}