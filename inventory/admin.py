from django.contrib import admin
from django.utils.html import format_html
from .models import Supplier, Produk, Transaksi, TransaksiDetail, Customer, Kategori, StokHistory


# ============================================
# SUPPLIER ADMIN
# ============================================
@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['id', 'nama_supplier', 'kontak', 'email', 'status_badge', 'jumlah_produk']
    search_fields = ['nama_supplier', 'kontak', 'email']
    list_filter = ['status']
    list_display_links = ['id', 'nama_supplier']
    list_per_page = 25
    
    def jumlah_produk(self, obj):
        return obj.produk.count()  # ✅ FIXED
    jumlah_produk.short_description = 'Jumlah Produk'
    
    def status_badge(self, obj):
        if obj.status == 'AKTIF':
            return format_html('<span style="color: green;">●</span> Aktif')
        return format_html('<span style="color: red;">●</span> Non-Aktif')
    status_badge.short_description = 'Status'
    
    fieldsets = (
        ('Informasi Supplier', {
            'fields': ('nama_supplier', 'kontak', 'email', 'status')
        }),
        ('Alamat', {
            'fields': ('alamat',)
        }),
    )


# ============================================
# KATEGORI ADMIN
# ============================================
@admin.register(Kategori)
class KategoriAdmin(admin.ModelAdmin):
    list_display = ['id', 'nama_kategori', 'jumlah_produk', 'deskripsi_short']
    search_fields = ['nama_kategori']
    list_display_links = ['id', 'nama_kategori']
    
    def jumlah_produk(self, obj):
        return obj.produk.count()  # ✅ FIXED
    jumlah_produk.short_description = 'Jumlah Produk'
    
    def deskripsi_short(self, obj):
        if obj.deskripsi:
            return obj.deskripsi[:50] + '...' if len(obj.deskripsi) > 50 else obj.deskripsi
        return '-'
    deskripsi_short.short_description = 'Deskripsi'


# ============================================
# PRODUK ADMIN
# ============================================
@admin.register(Produk)
class ProdukAdmin(admin.ModelAdmin):
    list_display = [
        'id', 
        'kode_produk',  # ✅ TAMBAH FIELD BARU
        'nama_produk', 
        'kategori', 
        'supplier', 
        'harga_beli_formatted', 
        'harga_jual_formatted', 
        'stok_display',  # ✅ UPDATE
        'status_badge',  # ✅ TAMBAH
        'margin',
        'tanggal_ditambahkan'
    ]
    
    list_filter = ['kategori', 'supplier', 'status', 'tanggal_ditambahkan']
    search_fields = ['kode_produk', 'nama_produk', 'supplier__nama_supplier']  # ✅ TAMBAH kode_produk
    list_display_links = ['id', 'kode_produk', 'nama_produk']
    list_per_page = 50
    readonly_fields = ['tanggal_ditambahkan', 'tanggal_diubah', 'margin', 'margin_persen']
    autocomplete_fields = ['supplier', 'kategori']
    
    def harga_beli_formatted(self, obj):
        return f"Rp {obj.harga_beli:,.0f}"
    harga_beli_formatted.short_description = 'Harga Beli'
    
    def harga_jual_formatted(self, obj):
        return f"Rp {obj.harga_jual:,.0f}"
    harga_jual_formatted.short_description = 'Harga Jual'
    
    def stok_display(self, obj):
        """Display stok dengan warning jika menipis"""
        if obj.is_stok_menipis:
            return format_html(
                '<span style="color: red; font-weight: bold;">⚠️ {}</span>',
                obj.stok
            )
        return obj.stok
    stok_display.short_description = 'Stok'
    
    def status_badge(self, obj):
        if obj.status == 'AKTIF':
            return format_html('<span style="color: green;">●</span> Aktif')
        return format_html('<span style="color: red;">●</span> Non-Aktif')
    status_badge.short_description = 'Status'
    
    def margin(self, obj):
        if not obj.harga_jual or not obj.harga_beli:
            return "-"
        return f"Rp {obj.harga_jual - obj.harga_beli:,.0f}"

    margin.short_description = 'Margin'
    
    def margin_persen(self, obj):
        if not obj.harga_beli or not obj.harga_jual:
            return "-"
        if obj.harga_beli == 0:
            return "0%"
        persen = ((obj.harga_jual - obj.harga_beli) / obj.harga_beli) * 100
        return f"{persen:.1f}%"

    margin_persen.short_description = 'Margin %'

    fieldsets = (
        ('Informasi Produk', {
            'fields': ('kode_produk', 'nama_produk', 'kategori', 'supplier', 'status')
        }),
        ('Harga', {
            'fields': ('harga_beli', 'harga_jual', 'margin', 'margin_persen')
        }),
        ('Stok', {
            'fields': ('stok', 'stok_minimum')
        }),
        ('Metadata', {
            'fields': ('tanggal_ditambahkan', 'tanggal_diubah'),
            'classes': ('collapse',)
        }),
    )


# ============================================
# TRANSAKSI DETAIL INLINE
# ============================================
class TransaksiDetailInline(admin.TabularInline):
    model = TransaksiDetail
    extra = 1
    min_num = 1
    fields = ['produk', 'jumlah', 'harga_satuan', 'subtotal']
    readonly_fields = ['subtotal']
    autocomplete_fields = ['produk']


# ============================================
# TRANSAKSI ADMIN
# ============================================
@admin.register(Transaksi)
class TransaksiAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'nomor_transaksi',  # ✅ TAMBAH
        'jenis_transaksi',
        'customer',
        'status_pembayaran_badge',  # ✅ TAMBAH
        'metode_pembayaran',  # ✅ TAMBAH
        'total_formatted',
        'jumlah_items',
        'tanggal_transaksi',
    ]
    
    list_filter = [
        'jenis_transaksi', 
        'status_pembayaran',  # ✅ TAMBAH
        'metode_pembayaran',  # ✅ TAMBAH
        'tanggal_transaksi'
    ]
    search_fields = ['nomor_transaksi', 'keterangan', 'customer__nama_customer']  # ✅ UPDATE
    list_display_links = ['id', 'nomor_transaksi']
    list_per_page = 50
    readonly_fields = ['nomor_transaksi', 'total_keseluruhan', 'tanggal_transaksi']
    date_hierarchy = 'tanggal_transaksi'
    inlines = [TransaksiDetailInline]
    
    def total_formatted(self, obj):
        return f"Rp {obj.total_keseluruhan:,.0f}"
    total_formatted.short_description = 'Total'
    
    def jumlah_items(self, obj):
        return obj.items.count()
    jumlah_items.short_description = 'Items'
    
    def status_pembayaran_badge(self, obj):
        colors = {
            'LUNAS': 'green',
            'BELUM_LUNAS': 'red',
            'CICILAN': 'orange'
        }
        color = colors.get(obj.status_pembayaran, 'gray')
        return format_html(
            '<span style="color: {};">●</span> {}',
            color,
            obj.get_status_pembayaran_display()
        )
    status_pembayaran_badge.short_description = 'Status Pembayaran'
    
    fieldsets = (
        ('Informasi Transaksi', {
            'fields': ('nomor_transaksi', 'jenis_transaksi', 'customer', 'keterangan')
        }),
        ('Pembayaran', {
            'fields': ('status_pembayaran', 'metode_pembayaran', 'total_keseluruhan')
        }),
        ('Metadata', {
            'fields': ('tanggal_transaksi',),
            'classes': ('collapse',)
        }),
    )


# ============================================
# TRANSAKSI DETAIL ADMIN
# ============================================
@admin.register(TransaksiDetail)
class TransaksiDetailAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'transaksi',
        'produk',
        'jumlah',
        'harga_satuan_formatted',
        'subtotal_formatted'
    ]
    
    list_filter = ['transaksi__jenis_transaksi', 'produk']
    search_fields = ['produk__nama_produk', 'produk__kode_produk', 'transaksi__nomor_transaksi']
    list_display_links = ['id']
    list_per_page = 50
    readonly_fields = ['subtotal']
    autocomplete_fields = ['transaksi', 'produk']
    
    def harga_satuan_formatted(self, obj):
        return f"Rp {obj.harga_satuan:,.0f}"
    harga_satuan_formatted.short_description = 'Harga Satuan'
    
    def subtotal_formatted(self, obj):
        return f"Rp {obj.subtotal:,.0f}"
    subtotal_formatted.short_description = 'Subtotal'


# ============================================
# TRANSAKSI INLINE UNTUK CUSTOMER
# ============================================
class TransaksiInlineForCustomer(admin.TabularInline):
    model = Transaksi
    extra = 0
    fields = ['nomor_transaksi', 'jenis_transaksi', 'total_keseluruhan', 'status_pembayaran', 'tanggal_transaksi']
    readonly_fields = ['nomor_transaksi', 'jenis_transaksi', 'total_keseluruhan', 'status_pembayaran', 'tanggal_transaksi']
    can_delete = False
    
    def has_add_permission(self, request, obj=None):
        return False
    

# ============================================
# CUSTOMER ADMIN
# ============================================
@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = [
        'id', 'nama_customer', 'tipe_customer',
        'no_telepon', 'email', 
        'status_badge',
        'jumlah_transaksi',  # ← TAMBAHAN BARU
        'tanggal_daftar'
    ]
    search_fields = ['nama_customer', 'no_telepon', 'email']
    list_filter = ['tipe_customer', 'status', 'tanggal_daftar']
    list_display_links = ['id', 'nama_customer']
    list_per_page = 50
    readonly_fields = ['tanggal_daftar', 'jumlah_transaksi']  # ← TAMBAHAN BARU
    inlines = [TransaksiInlineForCustomer]  # ← TAMBAHAN BARU (INI YANG PENTING!)
    
    def status_badge(self, obj):
        if obj.status == 'AKTIF':
            return format_html('<span style="color: green;">●</span> Aktif')
        return format_html('<span style="color: red;">●</span> Non-Aktif')
    status_badge.short_description = 'Status'
    
    # ← METHOD BARU
    def jumlah_transaksi(self, obj):
        return obj.transaksi.count()
    jumlah_transaksi.short_description = 'Total Transaksi'
    
    fieldsets = (
        ('Informasi Customer', {
            'fields': ('nama_customer', 'tipe_customer', 'status', 'no_telepon', 'email')
        }),
        ('Alamat', {
            'fields': ('alamat',)
        }),
        ('Statistik', {  # ← SECTION BARU
            'fields': ('jumlah_transaksi',),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('tanggal_daftar',),
            'classes': ('collapse',)
        }),
    )


# ============================================
# STOK HISTORY ADMIN (BONUS)
# ============================================
@admin.register(StokHistory)
class StokHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'tanggal',
        'produk',
        'jenis_mutasi_badge',
        'jumlah',
        'stok_sebelum',
        'stok_sesudah',
        'keterangan_short'
    ]
    
    list_filter = ['jenis_mutasi', 'tanggal', 'produk']
    search_fields = ['produk__nama_produk', 'produk__kode_produk', 'keterangan']
    list_display_links = ['id']
    readonly_fields = ['tanggal']
    autocomplete_fields = ['produk', 'transaksi_detail']
    date_hierarchy = 'tanggal'
    list_per_page = 100
    
    def jenis_mutasi_badge(self, obj):
        colors = {
            'MASUK': 'green',
            'KELUAR': 'red',
            'ADJUST': 'orange'
        }
        color = colors.get(obj.jenis_mutasi, 'gray')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_jenis_mutasi_display()
        )
    jenis_mutasi_badge.short_description = 'Jenis Mutasi'
    
    def keterangan_short(self, obj):
        if obj.keterangan:
            return obj.keterangan[:50] + '...' if len(obj.keterangan) > 50 else obj.keterangan
        return '-'
    keterangan_short.short_description = 'Keterangan'
    
    # Nonaktifkan add/edit (hanya bisa lihat history)
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False