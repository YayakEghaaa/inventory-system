from django.db import models

# Model 1: Supplier
class Supplier(models.Model):
    nama_supplier = models.CharField(max_length=100)
    kontak = models.CharField(max_length=15)
    alamat = models.TextField()
    email = models.EmailField(blank=True, null=True)
    
    def __str__(self):
        return self.nama_supplier
    
    class Meta:
        verbose_name = "Supplier"
        verbose_name_plural = "Suppliers"


# Model 2: Produk
class Produk(models.Model):
    KATEGORI_CHOICES = [
        ('MAKANAN', 'Makanan'),
        ('MINUMAN', 'Minuman'),
        ('SNACK', 'Snack'),
        ('LAINNYA', 'Lainnya'),
    ]
    
    nama_produk = models.CharField(max_length=100)
    kategori = models.CharField(max_length=20, choices=KATEGORI_CHOICES, default='LAINNYA')
    harga_beli = models.DecimalField(max_digits=10, decimal_places=2)
    harga_jual = models.DecimalField(max_digits=10, decimal_places=2)
    stok = models.IntegerField(default=0)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT, related_name='produk')
    tanggal_ditambahkan = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.nama_produk
    
    class Meta:
        verbose_name = "Produk"
        verbose_name_plural = "Produk"

# Model 3: Transaksi (Header only)
class Transaksi(models.Model):
    JENIS_CHOICES = [
        ('PEMBELIAN', 'Pembelian'),
        ('PENJUALAN', 'Penjualan'),
    ]
    
    jenis_transaksi = models.CharField(max_length=20, choices=JENIS_CHOICES)
    total_keseluruhan = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tanggal_transaksi = models.DateTimeField(auto_now_add=True)
    keterangan = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.jenis_transaksi} - {self.tanggal_transaksi.strftime('%Y-%m-%d')}"
    
    class Meta:
        verbose_name = "Transaksi"
        verbose_name_plural = "Transaksi"
        ordering = ['-tanggal_transaksi']


# Model 4: TransaksiDetail (Items) ← BARU!
class TransaksiDetail(models.Model):
    transaksi = models.ForeignKey(Transaksi, on_delete=models.CASCADE, related_name='items')
    produk = models.ForeignKey(Produk, on_delete=models.PROTECT)
    jumlah = models.IntegerField()
    harga_satuan = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, editable=False)
    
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
                print(f"✅ PEMBELIAN: Stok {self.produk.nama_produk} bertambah {self.jumlah}")
            
            elif self.transaksi.jenis_transaksi == 'PENJUALAN':
                if self.produk.stok < self.jumlah:
                    raise ValueError(
                        f"Stok {self.produk.nama_produk} tidak cukup! "
                        f"Tersedia: {self.produk.stok}, Diminta: {self.jumlah}"
                    )
                self.produk.stok -= self.jumlah
                self.produk.save()
                print(f"✅ PENJUALAN: Stok {self.produk.nama_produk} berkurang {self.jumlah}")
    
    def __str__(self):
        return f"{self.produk.nama_produk} x{self.jumlah}"
    
    class Meta:
        verbose_name = "Detail Transaksi"
        verbose_name_plural = "Detail Transaksi"