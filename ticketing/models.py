from django.db import models
from django.utils import timezone
from datetime import timedelta

class Destinasi(models.Model):
    KABUPATEN_CHOICES = [
        ('Mataram', 'Kota Mataram'),
        ('Lombok Barat', 'Kab. Lombok Barat'),
        ('Lombok Tengah', 'Kab. Lombok Tengah'),
        ('Lombok Timur', 'Kab. Lombok Timur'),
        ('Lombok Utara', 'Kab. Lombok Utara'),
        ('Sumbawa Barat', 'Kab. Sumbawa Barat'),
        ('Sumbawa', 'Kab. Sumbawa'),
        ('Dompu', 'Kab. Dompu'),
        ('Bima', 'Kab. Bima'),
        ('Kota Bima', 'Kota Bima'),
    ]
    
    nama = models.CharField(max_length=100)
    kabupaten = models.CharField(max_length=50, choices=KABUPATEN_CHOICES)
    gambar = models.ImageField(upload_to='wisata/')
    lokasi_map = models.URLField(help_text="Link Google Maps")
    harga_tiket = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.nama

    def get_stats(self):
        now = timezone.now()
        return {
            'hari': self.tiket_set.filter(status='Paid', tgl_bayar__date=now.date()).count(),
            'minggu': self.tiket_set.filter(status='Paid', tgl_bayar__gte=now - timedelta(days=7)).count(),
            'bulan': self.tiket_set.filter(status='Paid', tgl_bayar__month=now.month, tgl_bayar__year=now.year).count(),
            'tahun': self.tiket_set.filter(status='Paid', tgl_bayar__year=now.year).count(),
        }

class Tiket(models.Model):
    # Pilihan untuk disimpan di database
    WISATAWAN_CHOICES = [('Lokal', 'Domestik (KTP)'), ('WNA', 'Mancanegara (Paspor)')]
    KATEGORI_CHOICES = [('Umum', 'Umum'), ('Pelajar', 'Pelajar'), ('Anak-anak', 'Anak-anak')]

    destinasi = models.ForeignKey(Destinasi, on_delete=models.CASCADE)
    nama_pengunjung = models.CharField(max_length=100)
    
    # --- Field Tambahan Baru ---
    jenis_wisatawan = models.CharField(max_length=20, choices=WISATAWAN_CHOICES, default='Lokal')
    kategori = models.CharField(max_length=20, choices=KATEGORI_CHOICES, default='Umum')
    total_bayar = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    # ---------------------------

    tgl_kunjungan = models.DateField()
    status = models.CharField(max_length=20, default='Pending') 
    tgl_bayar = models.DateTimeField(null=True, blank=True)
    kode_qr = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return f"{self.nama_pengunjung} - {self.destinasi.nama} ({self.kode_qr})"