from django.urls import path
from . import views

urlpatterns = [
    path('generate-data/', views.generate_data_view, name='generate_data'),
]