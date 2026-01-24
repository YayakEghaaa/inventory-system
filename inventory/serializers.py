from rest_framework import serializers
from .models import Supplier, Produk, Transaksi, TransaksiDetail, Customer, Kategori, StokHistory


# ============================================
# SUPPLIER SERIALIZER
# ============================================
class SupplierSerializer(serializers.ModelSerializer):
    jumlah_produk = serializers.SerializerMethodField()
    
    class Meta:
        model = Supplier
        fields = '__all__'
    
    def get_jumlah_produk(self, obj):
        return obj.produk.count()  # ✅ FIXED: sekarang pakai 'produk'


# ============================================
# KATEGORI SERIALIZER
# ============================================
class KategoriSerializer(serializers.ModelSerializer):
    jumlah_produk = serializers.SerializerMethodField()
    
    class Meta:
        model = Kategori
        fields = ['id', 'nama_kategori', 'deskripsi', 'jumlah_produk']
    
    def get_jumlah_produk(self, obj):
        return obj.produk.count()  # ✅ FIXED: sekarang pakai 'produk'


# ============================================
# PRODUK SERIALIZER
# ============================================
class ProdukSerializer(serializers.ModelSerializer):
    supplier_nama = serializers.CharField(source='supplier.nama_supplier', read_only=True)
    kategori_nama = serializers.CharField(source='kategori.nama_kategori', read_only=True)
    
    # Field tambahan (computed)
    margin_rupiah = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    margin_persen = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)
    is_stok_menipis = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Produk
        fields = [
            'id', 'kode_produk', 'nama_produk', 
            'kategori', 'kategori_nama',
            'supplier', 'supplier_nama',
            'harga_beli', 'harga_jual',
            'margin_rupiah', 'margin_persen',
            'stok', 'stok_minimum', 'is_stok_menipis',
            'status',
            'tanggal_ditambahkan', 'tanggal_diubah'
        ]
        read_only_fields = ['tanggal_ditambahkan', 'tanggal_diubah']
    
    def validate_kode_produk(self, value):
        """Validasi kode produk harus unique"""
        # Cek jika update (bukan create)
        if self.instance:
            # Skip validasi jika kode tidak berubah
            if self.instance.kode_produk == value:
                return value
        
        # Cek duplikasi
        if Produk.objects.filter(kode_produk=value).exists():
            raise serializers.ValidationError("Kode produk sudah digunakan!")
        
        return value
    
    def validate(self, data):
        """Validasi harga jual harus lebih besar dari harga beli"""
        harga_beli = data.get('harga_beli', self.instance.harga_beli if self.instance else None)
        harga_jual = data.get('harga_jual', self.instance.harga_jual if self.instance else None)
        
        if harga_beli and harga_jual and harga_jual <= harga_beli:
            raise serializers.ValidationError({
                'harga_jual': 'Harga jual harus lebih besar dari harga beli!'
            })
        
        return data


# ============================================
# TRANSAKSI DETAIL SERIALIZER
# ============================================
class TransaksiDetailSerializer(serializers.ModelSerializer):
    produk_nama = serializers.CharField(source='produk.nama_produk', read_only=True)
    produk_kode = serializers.CharField(source='produk.kode_produk', read_only=True)
    
    class Meta:
        model = TransaksiDetail
        fields = ['id', 'produk', 'produk_kode', 'produk_nama', 'jumlah', 'harga_satuan', 'subtotal']
        read_only_fields = ['subtotal']


# ============================================
# TRANSAKSI SERIALIZER
# ============================================
class TransaksiSerializer(serializers.ModelSerializer):
    items = TransaksiDetailSerializer(many=True)
    customer_nama = serializers.CharField(source='customer.nama_customer', read_only=True)
    
    class Meta:
        model = Transaksi
        fields = [
            'id', 'nomor_transaksi', 'jenis_transaksi',
            'customer', 'customer_nama',
            'status_pembayaran', 'metode_pembayaran',
            'total_keseluruhan', 'tanggal_transaksi', 
            'keterangan', 'items'
        ]
        read_only_fields = ['nomor_transaksi', 'total_keseluruhan', 'tanggal_transaksi']
    
    def validate(self, data):
        """
        Validasi stok sebelum create transaksi
        """
        jenis_transaksi = data.get('jenis_transaksi')
        items = data.get('items', [])
        customer = data.get('customer')
        
        # Validasi: PENJUALAN harus ada customer
        if jenis_transaksi == 'PENJUALAN' and not customer:
            raise serializers.ValidationError({
                'customer': 'Customer wajib diisi untuk transaksi penjualan!'
            })
        
        # Validasi: Minimal 1 item
        if not items:
            raise serializers.ValidationError({
                'items': 'Transaksi harus memiliki minimal 1 item!'
            })
        
        # Kalau PENJUALAN, cek stok semua item
        if jenis_transaksi == 'PENJUALAN':
            for item in items:
                produk = item['produk']
                jumlah = item['jumlah']
                
                # Cek stok cukup atau tidak
                if produk.stok < jumlah:
                    raise serializers.ValidationError({
                        'items': f'Stok {produk.nama_produk} tidak cukup! '
                                f'Tersedia: {produk.stok}, Diminta: {jumlah}'
                    })
        
        return data
    
    def create(self, validated_data):
        # Extract items data
        items_data = validated_data.pop('items')
        
        # Create transaksi header
        transaksi = Transaksi.objects.create(**validated_data)
        
        # Create detail items
        total = 0
        for item_data in items_data:
            detail = TransaksiDetail.objects.create(
                transaksi=transaksi,
                **item_data
            )
            total += detail.subtotal
        
        # Update total transaksi
        transaksi.total_keseluruhan = total
        transaksi.save()
        
        return transaksi


# ============================================
# CUSTOMER SERIALIZER
# ============================================
class CustomerSerializer(serializers.ModelSerializer):
    jumlah_transaksi = serializers.SerializerMethodField()
    total_pembelian = serializers.SerializerMethodField()
    
    class Meta:
        model = Customer
        fields = '__all__'
        read_only_fields = ['tanggal_daftar']
    
    def get_jumlah_transaksi(self, obj):
        return obj.transaksi.count()
    
    def get_total_pembelian(self, obj):
        """Total nilai transaksi customer"""
        from django.db.models import Sum
        total = obj.transaksi.filter(
            jenis_transaksi='PENJUALAN'
        ).aggregate(
            total=Sum('total_keseluruhan')
        )['total']
        return total or 0


# ============================================
# STOK HISTORY SERIALIZER (BONUS)
# ============================================
class StokHistorySerializer(serializers.ModelSerializer):
    produk_nama = serializers.CharField(source='produk.nama_produk', read_only=True)
    produk_kode = serializers.CharField(source='produk.kode_produk', read_only=True)
    
    class Meta:
        model = StokHistory
        fields = [
            'id', 'produk', 'produk_kode', 'produk_nama',
            'jenis_mutasi', 'jumlah',
            'stok_sebelum', 'stok_sesudah',
            'keterangan', 'tanggal'
        ]
        read_only_fields = ['tanggal']