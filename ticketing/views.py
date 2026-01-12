from django.shortcuts import render, redirect, get_object_or_404
from .models import Destinasi, Tiket
from django.db.models import Q
from django.utils import timezone
import uuid

def index(request):
    # Ambil daftar kabupaten dari model
    list_kabupaten = Destinasi.KABUPATEN_CHOICES
    
    query = request.GET.get('q', '')
    kab_selected = request.GET.get('kabupaten', 'Semua')
    now = timezone.now()
    
    # 1. Logika Filter Wisata
    wisata_qs = Destinasi.objects.all()
    if query:
        wisata_qs = wisata_qs.filter(nama__icontains=query)
    if kab_selected != 'Semua':
        wisata_qs = wisata_qs.filter(kabupaten=kab_selected)

    # 2. Menyiapkan data untuk looping di HTML
    wisata_data = []
    for w in wisata_qs:
        wisata_data.append({
            'info': w,
            'stats': w.get_stats()
        })

    # 3. Statistik Global
    global_hari = Tiket.objects.filter(status='Paid', tgl_bayar__date=now.date()).count()
    global_bulan = Tiket.objects.filter(status='Paid', tgl_bayar__month=now.month, tgl_bayar__year=now.year).count()
    global_tahun = Tiket.objects.filter(status='Paid', tgl_bayar__year=now.year).count()

    context = {
        'wisata_data': wisata_data,
        'total_wisata': Destinasi.objects.count(),
        'global_hari': global_hari,
        'global_bulan': global_bulan,
        'global_tahun': global_tahun,
        'list_kabupaten': list_kabupaten,
        'kab_sekarang': kab_selected,
    }
    return render(request, 'index.html', context)

# --- FUNGSI BARU UNTUK PROSES PESANAN ---
def pesan_tiket(request, destinasi_id):
    if request.method == 'POST':
        wisata = get_object_or_404(Destinasi, id=destinasi_id)
        
        # Ambil data dari form modal
        nama = request.POST.get('nama_pengunjung')
        tgl_kunjungan = request.POST.get('tgl_kunjungan')
        jenis_wisatawan = request.POST.get('jenis_wisatawan') # Lokal/WNA
        kategori = request.POST.get('kategori') # Umum/Pelajar/Anak
        
        # Logika Perhitungan Harga Diskon (Opsional untuk ditampilkan di tiket)
        harga_dasar = float(wisata.harga_tiket)
        if jenis_wisatawan == 'WNA':
            harga_dasar *= 2  # WNA lebih mahal 2x lipat
        
        if kategori == 'Pelajar' or kategori == 'Anak-anak':
            harga_dasar *= 0.5 # Diskon 50%
            
        # Simpan Tiket ke Database
        tiket_baru = Tiket.objects.create(
            destinasi=wisata,
            nama_pengunjung=nama,
            tgl_kunjungan=tgl_kunjungan,
            status='Paid',
            tgl_bayar=timezone.now(),
            kode_qr=str(uuid.uuid4()).upper()[:8] # Generate 8 kode unik
        )
        
        # Langsung tampilkan halaman tiket digital setelah klik pesan
        return render(request, 'tiket_digital.html', {
            'tiket': tiket_baru, 
            'harga_final': harga_dasar
        })
    
    return redirect('index')