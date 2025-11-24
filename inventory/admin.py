from django.contrib import admin
from .models import Supplier, Produk, Transaksi, TransaksiDetail


# ============================================
# SUPPLIER ADMIN
# ============================================
@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['id', 'nama_supplier', 'kontak', 'email', 'jumlah_produk']
    search_fields = ['nama_supplier', 'kontak', 'email']
    list_display_links = ['id', 'nama_supplier']
    list_per_page = 25
    
    def jumlah_produk(self, obj):
        return obj.produk.count()
    jumlah_produk.short_description = 'Jumlah Produk'
    
    fieldsets = (
        ('Informasi Supplier', {
            'fields': ('nama_supplier', 'kontak', 'email')
        }),
        ('Alamat', {
            'fields': ('alamat',)
        }),
    )


# ============================================
# PRODUK ADMIN
# ============================================
@admin.register(Produk)
class ProdukAdmin(admin.ModelAdmin):
    list_display = [
        'id', 
        'nama_produk', 
        'kategori', 
        'supplier', 
        'harga_beli_formatted', 
        'harga_jual_formatted', 
        'stok',
        'margin',
        'tanggal_ditambahkan'
    ]
    
    list_filter = ['kategori', 'supplier', 'tanggal_ditambahkan']
    search_fields = ['nama_produk', 'supplier__nama_supplier']
    list_display_links = ['id', 'nama_produk']
    list_per_page = 50
    readonly_fields = ['tanggal_ditambahkan', 'margin', 'margin_persen']
    autocomplete_fields = ['supplier']
    
    def harga_beli_formatted(self, obj):
        return f"Rp {obj.harga_beli:,.0f}"
    harga_beli_formatted.short_description = 'Harga Beli'
    
    def harga_jual_formatted(self, obj):
        return f"Rp {obj.harga_jual:,.0f}"
    harga_jual_formatted.short_description = 'Harga Jual'
    
    def margin(self, obj):
        margin = obj.harga_jual - obj.harga_beli
        return f"Rp {margin:,.0f}"
    margin.short_description = 'Margin'
    
    def margin_persen(self, obj):
        if obj.harga_beli > 0:
            persen = ((obj.harga_jual - obj.harga_beli) / obj.harga_beli) * 100
            return f"{persen:.1f}%"
        return "0%"
    margin_persen.short_description = 'Margin %'
    
    fieldsets = (
        ('Informasi Produk', {
            'fields': ('nama_produk', 'kategori', 'supplier')
        }),
        ('Harga', {
            'fields': ('harga_beli', 'harga_jual', 'margin', 'margin_persen')
        }),
        ('Stok', {
            'fields': ('stok',)
        }),
        ('Metadata', {
            'fields': ('tanggal_ditambahkan',),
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
        'jenis_transaksi',
        'total_formatted',
        'jumlah_items',
        'tanggal_transaksi',
        'keterangan_short'
    ]
    
    list_filter = ['jenis_transaksi', 'tanggal_transaksi']
    search_fields = ['keterangan']
    list_display_links = ['id', 'jenis_transaksi']
    list_per_page = 50
    readonly_fields = ['total_keseluruhan', 'tanggal_transaksi']
    date_hierarchy = 'tanggal_transaksi'
    inlines = [TransaksiDetailInline]
    
    def total_formatted(self, obj):
        return f"Rp {obj.total_keseluruhan:,.0f}"
    total_formatted.short_description = 'Total'
    
    def jumlah_items(self, obj):
        return obj.items.count()
    jumlah_items.short_description = 'Items'
    
    def keterangan_short(self, obj):
        if obj.keterangan:
            return obj.keterangan[:50] + '...' if len(obj.keterangan) > 50 else obj.keterangan
        return '-'
    keterangan_short.short_description = 'Keterangan'
    
    fieldsets = (
        ('Informasi Transaksi', {
            'fields': ('jenis_transaksi', 'keterangan')
        }),
        ('Total', {
            'fields': ('total_keseluruhan',)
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
    search_fields = ['produk__nama_produk', 'transaksi__id']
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