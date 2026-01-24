from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal

# ============================================
# MODEL 1: SUPPLIER
# ============================================
class Supplier(models.Model):
    nama_supplier = models.CharField(max_length=100)
    kontak = models.CharField(max_length=15)
    alamat = models.TextField()
    email = models.EmailField(blank=True, null=True)
    status = models.CharField(
        max_length=10,
        choices=[('AKTIF', 'Aktif'), ('NON_AKTIF', 'Non-Aktif')],
        default='AKTIF'
    )
    
    def __str__(self):
        return self.nama_supplier
    
    class Meta:
        verbose_name = "Supplier"
        verbose_name_plural = "Suppliers"
        ordering = ['nama_supplier']


# ============================================
# MODEL 2: KATEGORI
# ============================================
class Kategori(models.Model):
    nama_kategori = models.CharField(max_length=100, unique=True)
    deskripsi = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return self.nama_kategori
    
    class Meta:
        verbose_name = "Kategori"
        verbose_name_plural = "Kategori"
        ordering = ['nama_kategori']


# ============================================
# MODEL 3: PRODUK
# ============================================
class Produk(models.Model):    
    # Kode unik produk (SKU/Barcode)
    kode_produk = models.CharField(
        max_length=50, 
        unique=True,
        help_text="Kode unik produk (SKU/Barcode)"
    )
    nama_produk = models.CharField(max_length=100)
    
    # ForeignKey ke Kategori (FIXED: related_name konsisten)
    kategori = models.ForeignKey(
        Kategori,
        on_delete=models.PROTECT,
        related_name='produk'  # ← FIXED: Sekarang konsisten!
    )
    
    # ForeignKey ke Supplier
    supplier = models.ForeignKey(
        Supplier, 
        on_delete=models.PROTECT, 
        related_name='produk'
    )
    
    # Harga
    harga_beli = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    harga_jual = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    
    # Stok
    stok = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )
    stok_minimum = models.IntegerField(
        default=5,
        help_text="Alert jika stok di bawah angka ini"
    )
    
    # Status
    status = models.CharField(
        max_length=10,
        choices=[('AKTIF', 'Aktif'), ('NON_AKTIF', 'Non-Aktif')],
        default='AKTIF'
    )
    
    # Metadata
    tanggal_ditambahkan = models.DateTimeField(auto_now_add=True)
    tanggal_diubah = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.kode_produk} - {self.nama_produk}"
    
    @property
    def is_stok_menipis(self):
        """Cek apakah stok sudah menipis"""
        return self.stok <= self.stok_minimum
    
    @property
    def margin_rupiah(self):
        """Hitung margin dalam rupiah"""
        return self.harga_jual - self.harga_beli
    
    @property
    def margin_persen(self):
        """Hitung margin dalam persen"""
        if self.harga_beli > 0:
            return ((self.harga_jual - self.harga_beli) / self.harga_beli) * 100
        return 0
    
    class Meta:
        verbose_name = "Produk"
        verbose_name_plural = "Produk"
        ordering = ['nama_produk']


# ============================================
# MODEL 4: CUSTOMER
# ============================================
class Customer(models.Model):
    nama_customer = models.CharField(max_length=100)
    no_telepon = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)
    alamat = models.TextField()
    
    # Tipe customer untuk pricing berbeda (opsional)
    tipe_customer = models.CharField(
        max_length=10,
        choices=[
            ('RETAIL', 'Retail'),
            ('GROSIR', 'Grosir'),
            ('MEMBER', 'Member')
        ],
        default='RETAIL'
    )
    
    status = models.CharField(
        max_length=10,
        choices=[('AKTIF', 'Aktif'), ('NON_AKTIF', 'Non-Aktif')],
        default='AKTIF'
    )
    
    tanggal_daftar = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.nama_customer
    
    class Meta:
        verbose_name = "Customer"
        verbose_name_plural = "Customers"  
        ordering = ['-tanggal_daftar']


# ============================================
# MODEL 5: TRANSAKSI
# ============================================
class Transaksi(models.Model):
    JENIS_CHOICES = [
        ('PEMBELIAN', 'Pembelian'),
        ('PENJUALAN', 'Penjualan'),
    ]
    
    STATUS_PEMBAYARAN_CHOICES = [
        ('LUNAS', 'Lunas'),
        ('BELUM_LUNAS', 'Belum Lunas'),
        ('CICILAN', 'Cicilan'),
    ]
    
    METODE_PEMBAYARAN_CHOICES = [
        ('TUNAI', 'Tunai'),
        ('TRANSFER', 'Transfer Bank'),
        ('E_WALLET', 'E-Wallet'),
        ('KARTU_DEBIT', 'Kartu Debit'),
    ]
    
    # Nomor transaksi otomatis
    nomor_transaksi = models.CharField(
        max_length=50, 
        unique=True,
        editable=False,
        help_text="Nomor transaksi otomatis (TRX-YYYYMMDD-XXXX)"
    )
    
    jenis_transaksi = models.CharField(max_length=20, choices=JENIS_CHOICES)
    
    # Customer (hanya untuk PENJUALAN)
    customer = models.ForeignKey(
        Customer,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transaksi'
    )
    
    # Status & Metode Pembayaran
    status_pembayaran = models.CharField(
        max_length=20,
        choices=STATUS_PEMBAYARAN_CHOICES,
        default='LUNAS'
    )
    
    metode_pembayaran = models.CharField(
        max_length=20,
        choices=METODE_PEMBAYARAN_CHOICES,
        default='TUNAI'
    )
    
    # Total
    total_keseluruhan = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=0
    )
    
    # Metadata
    tanggal_transaksi = models.DateTimeField(auto_now_add=True)
    keterangan = models.TextField(blank=True, null=True)
    
    def save(self, *args, **kwargs):
        # Generate nomor transaksi otomatis
        if not self.nomor_transaksi:
            from django.utils import timezone
            today = timezone.now()
            prefix = "TRX"
            date_str = today.strftime("%Y%m%d")
            
            # Hitung jumlah transaksi hari ini
            count = Transaksi.objects.filter(
                nomor_transaksi__startswith=f"{prefix}-{date_str}"
            ).count() + 1
            
            self.nomor_transaksi = f"{prefix}-{date_str}-{count:04d}"
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.nomor_transaksi} - {self.jenis_transaksi}"
    
    class Meta:
        ordering = ['-tanggal_transaksi']
        verbose_name = "Transaksi"
        verbose_name_plural = "Transaksi"


# ============================================
# MODEL 6: TRANSAKSI DETAIL
# ============================================
class TransaksiDetail(models.Model):
    transaksi = models.ForeignKey(
        Transaksi, 
        on_delete=models.CASCADE, 
        related_name='items'
    )
    produk = models.ForeignKey(
        Produk, 
        on_delete=models.PROTECT
    )
    jumlah = models.IntegerField(
        validators=[MinValueValidator(1)]
    )
    harga_satuan = models.DecimalField(
        max_digits=10, 
        decimal_places=2
    )
    subtotal = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        editable=False
    )
    
    def save(self, *args, **kwargs): 
        # Hitung subtotal
        self.subtotal = self.jumlah * self.harga_satuan
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        # Update stok produk (hanya jika baru dibuat)
        if is_new:
            if self.transaksi.jenis_transaksi == 'PEMBELIAN':
                self.produk.stok += self.jumlah
                self.produk.save()
            
            elif self.transaksi.jenis_transaksi == 'PENJUALAN':
                if self.produk.stok < self.jumlah:
                    raise ValueError(
                        f"Stok {self.produk.nama_produk} tidak cukup! "
                        f"Tersedia: {self.produk.stok}, Diminta: {self.jumlah}"
                    )
                self.produk.stok -= self.jumlah
                self.produk.save()
    
    def __str__(self):
        return f"{self.produk.nama_produk} x{self.jumlah}"
    
    class Meta:
        verbose_name = "Detail Transaksi"
        verbose_name_plural = "Detail Transaksi"


# ============================================
# MODEL 7: STOK HISTORY (BONUS - Audit Trail)
# ============================================
class StokHistory(models.Model):
    JENIS_MUTASI_CHOICES = [
        ('MASUK', 'Stok Masuk'),
        ('KELUAR', 'Stok Keluar'),
        ('ADJUST', 'Penyesuaian'),
    ]
    
    produk = models.ForeignKey(
        Produk,
        on_delete=models.CASCADE,
        related_name='stok_history'
    )
    
    jenis_mutasi = models.CharField(
        max_length=10,
        choices=JENIS_MUTASI_CHOICES
    )
    
    jumlah = models.IntegerField()
    stok_sebelum = models.IntegerField()
    stok_sesudah = models.IntegerField()
    
    # Relasi ke transaksi detail (jika ada)
    transaksi_detail = models.ForeignKey(
        TransaksiDetail,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='stok_mutations'
    )
    
    keterangan = models.TextField(blank=True, null=True)
    tanggal = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.produk.nama_produk} - {self.jenis_mutasi} ({self.jumlah})"
    
    class Meta:
        ordering = ['-tanggal']
        verbose_name = "Riwayat Stok"
        verbose_name_plural = "Riwayat Stok"