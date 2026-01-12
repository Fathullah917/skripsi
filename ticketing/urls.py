from django.urls import path
from . import views

urlpatterns = [
    # Halaman utama (Dashboard Monitoring & Filter)
    path('', views.index, name='index'),
    
    # Path untuk memproses pemesanan tiket dan perhitungan harga
    # <int:destinasi_id> harus sama dengan nama parameter di views.py
    path('pesan/<int:destinasi_id>/', views.pesan_tiket, name='pesan_tiket'),
]