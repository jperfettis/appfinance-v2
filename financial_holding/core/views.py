from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import IntegrityError
from django.db.models import Avg

import csv
import json
from io import TextIOWrapper
from datetime import datetime # Necesitas importar datetime

# --- IMPORTACIONES DE MODELOS ---
from .models import Holding, Company, Stock, AuditLog, Rating 
# ---------------------------------

from .services import get_dashboard_data


@login_required
def home(request):
    try:
        # Obtener datos del dashboard desde el servicio
        context = get_dashboard_data()

        # Serializar datos a JSON para los gráficos
        price_data = [float(price) for price in context.get('price_data', [])]

        context['sector_labels_json'] = json.dumps(list(context.get('sector_labels', [])))
        context['sector_counts_json'] = json.dumps(list(context.get('sector_counts', [])))
        context['price_labels_json'] = json.dumps(list(context.get('price_labels', [])))
        context['price_data_json'] = json.dumps(price_data)

        # Manejar caso de holding no encontrado
        if 'message' in context:
            messages.info(request, context['message'])
            context['companies'] = []
            context['sector_labels_json'] = '[]'
            context['sector_counts_json'] = '[]'
            context['price_labels_json'] = '[]'
            context['price_data_json'] = '[]'

        return render(request, 'core/index.html', context)

    except Exception as e:
        messages.error(request, f"Error al cargar los datos: {e}")
        return render(request, 'core/index.html', {'companies': []})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)

            if user is not None:
                login(request, user)
                messages.success(request, f"¡Bienvenido, {username}!")
                return redirect('home')
            else:
                messages.error(request, "Nombre de usuario o contraseña inválidos.")
    else:
        form = AuthenticationForm()

    return render(request, 'core/login.html', {'form': form})


@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "Has cerrado sesión correctamente.")
    return redirect('login_view')


@login_required
def upload_csv(request):
    if request.method == 'POST':
        if 'csv_file' in request.FILES:
            csv_file = request.FILES['csv_file']

            # Verificar si el archivo es CSV
            if not csv_file.name.endswith('.csv'):
                messages.error(request, 'Este no es un archivo CSV. Por favor, sube un archivo válido.')
                return redirect('home')

            # Limpiar datos existentes para evitar duplicados
            Holding.objects.all().delete()

            # Crear holding de prueba si no existe
            holding, _ = Holding.objects.get_or_create(
                name="NUAM Exchange",
                defaults={'description': 'Holding financiero regional que integra las bolsas de Santiago, Colombia y Lima.'}
            )

            # Procesar archivo
            file_data = TextIOWrapper(csv_file.file, encoding='utf-8')
            reader = csv.reader(file_data, delimiter=';')
            next(reader)  # Saltar encabezados

            for row in reader:
                try:
                    if len(row) < 4:
                        continue

                    name, sector, ticker_symbol, current_price_str = row
                    current_price = float(current_price_str.replace('.', '').replace(',', '.')) # Limpieza de formato

                    company, _ = Company.objects.get_or_create(
                        name=name,
                        holding=holding,
                        defaults={'sector': sector}
                    )

                    stock, created_stock = Stock.objects.get_or_create(
                        company=company,
                        ticker_symbol=ticker_symbol,
                        defaults={'current_price': current_price}
                    )

                    if not created_stock:
                        stock.current_price = current_price
                        stock.save()

                except ValueError as e:
                    messages.error(request, f"Error de formato en una fila: {e}. Fila: {row}")
                except IndexError:
                    messages.error(request, "Error de formato en una fila. Verifica que todas las columnas estén presentes.")
                except IntegrityError as e:
                    messages.error(request, f"Error de integridad en los datos: {e}. Puede que haya duplicados.")
                except Exception as e:
                    messages.error(request, f"Error desconocido al procesar la fila {row}: {e}")

            messages.success(request, '¡El archivo CSV se ha cargado y procesado exitosamente!')
        else:
            messages.error(request, 'No se ha seleccionado ningún archivo.')

    return redirect('home')


# ----------------------------------------------------------------------
# VISTA CORREGIDA Y ACTUALIZADA: ingresar_calificaciones_view
# ----------------------------------------------------------------------
@login_required
def ingresar_calificaciones_view(request):
    if request.method == 'POST':
        try:
            # ATENCIÓN: AJUSTA ESTOS NOMBRES ('company_id', 'score_value', 'fecha_pago')
            # PARA QUE COINCIDAN EXACTAMENTE CON LOS ATRIBUTOS 'name' DE TUS INPUTS HTML DEL FORMULARIO.
            
            # 1. Obtener los datos del formulario (ejemplo de mapeo)
            company_id = request.POST.get('company_id') # Campo SELECT para la empresa
            score = request.POST.get('score_value')      # Campo del score
            date_str = request.POST.get('fecha_pago')    # Campo de la fecha
            analyst_name = request.user.username 
            
            # 2. Conversión y obtención de objetos
            # CRÍTICO: Usar el formato %d-%m-%Y para 'DD-MM-YYYY'
            date_of_rating = datetime.strptime(date_str, '%d-%m-%Y').date()
            company = Company.objects.get(id=company_id)
            
            # 3. CREAR Y GUARDAR la nueva Calificación (Rating)
            Rating.objects.create(
                company=company,
                score=score,
                date_of_rating=date_of_rating,
                analyst_name=analyst_name
                # Si agregaste el campo 'justification', añádelo aquí:
                # justification=request.POST.get('justification_text') 
            )
            
            messages.success(request, '¡Calificación ingresada exitosamente!')
            # 4. Redirigir a la vista de listado
            return redirect('gestion_calificaciones_view')

        except Company.DoesNotExist:
            messages.error(request, 'Error: La empresa seleccionada no existe.')
        except ValueError:
            messages.error(request, 'Error de formato en la fecha. Asegúrate de usar DD-MM-YYYY.')
        except Exception as e:
            messages.error(request, f"Error desconocido al guardar la calificación: {e}")
            # Si hay un error, volvemos a renderizar con la lista de empresas para que el usuario pueda reintentar
            companies = Company.objects.all().order_by('name')
            return render(request, 'core/ingresar_calificaciones.html', {'companies': companies})

    # Lógica para mostrar el formulario (método GET)
    companies = Company.objects.all().order_by('name')
    context = {'companies': companies}
    return render(request, 'core/ingresar_calificaciones.html', context)


@login_required
def gestion_calificaciones_view(request):
    """
    Muestra el listado de todas las calificaciones de riesgo ingresadas.
    """
    try:
        # Obtener todas las calificaciones, usando select_related para obtener los datos de la Company.
        ratings = Rating.objects.all().select_related('company').order_by('-date_of_rating', 'company__name')
        
        context = {'ratings': ratings}

        return render(request, 'core/gestion_calificaciones.html', context)
    
    except Exception as e:
        # Si hay un error en la consulta a la BD, mostramos el error
        messages.error(request, f"Error al cargar la gestión de calificaciones: {e}")
        return render(request, 'core/gestion_calificaciones.html', {'ratings': []})