from rest_framework import serializers
from decimal import Decimal, ROUND_HALF_UP
from django.db import transaction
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
# TRANSAKSI DETAIL SERIALIZER (FIXED)
# ============================================
class TransaksiDetailSerializer(serializers.ModelSerializer):
    produk_nama = serializers.CharField(
        source='produk.nama_produk',
        read_only=True
    )
    produk_kode = serializers.CharField(
        source='produk.kode_produk',
        read_only=True
    )

    class Meta:
        model = TransaksiDetail
        fields = [
            'id',
            'produk',
            'produk_kode',
            'produk_nama',
            'jumlah',
            'harga_satuan',
            'subtotal'
        ]
        read_only_fields = ['subtotal', 'harga_satuan'] 


# ============================================
# TRANSAKSI SERIALIZER (FIXED)
# ============================================
class TransaksiSerializer(serializers.ModelSerializer):
    items = TransaksiDetailSerializer(many=True)
    customer_nama = serializers.SerializerMethodField()

    class Meta:
        model = Transaksi
        fields = [
            'id',
            'nomor_transaksi',
            'jenis_transaksi',
            'customer',
            'customer_nama',
            'status_pembayaran',
            'metode_pembayaran',
            'keterangan',
            'total_keseluruhan',
            'tanggal_transaksi',
            'items',
        ]
        read_only_fields = [
            'nomor_transaksi',
            'total_keseluruhan',
            'tanggal_transaksi',
        ]

    def get_customer_nama(self, obj):
        return obj.customer.nama_customer if obj.customer else None

    def validate(self, data):
        """Validasi customer wajib untuk PENJUALAN"""
        jenis = data.get('jenis_transaksi')
        customer = data.get('customer')
        
        if jenis == 'PENJUALAN' and not customer:
            raise serializers.ValidationError({
                'customer': 'Customer wajib dipilih untuk transaksi penjualan!'
            })
        
        items = data.get('items', [])
        if not items or len(items) == 0:
            raise serializers.ValidationError({
                'items': 'Minimal harus ada 1 item produk!'
            })
        
        return data

    @transaction.atomic
    def create(self, validated_data):
        items_data = validated_data.pop('items')
        transaksi = Transaksi.objects.create(**validated_data)
        
        total = Decimal('0.00')

        for item_data in items_data:
            produk = item_data['produk']
            jumlah = int(item_data['jumlah'])

            # ✅ SET HARGA DI BACKEND (jangan terima dari frontend)
            if transaksi.jenis_transaksi == 'PEMBELIAN':
                harga = produk.harga_beli
            else:
                harga = produk.harga_jual

            # Konversi aman ke Decimal
            harga_satuan = Decimal(str(harga)).quantize(Decimal('0.01'))

            # Validasi stok untuk PENJUALAN
            if transaksi.jenis_transaksi == 'PENJUALAN':
                if produk.stok < jumlah:
                    raise serializers.ValidationError({
                        'items': f"Stok {produk.nama_produk} tidak cukup! Tersedia: {produk.stok}"
                    })

            # Buat detail transaksi
            detail = TransaksiDetail.objects.create(
                transaksi=transaksi,
                produk=produk,
                jumlah=jumlah,
                harga_satuan=harga_satuan,  # ✅ Set dari backend
            )

            total += detail.subtotal

            # Update stok
            if transaksi.jenis_transaksi == 'PENJUALAN':
                stok_sebelum = produk.stok
                produk.stok -= jumlah
                produk.save()
                
                StokHistory.objects.create(
                    produk=produk,
                    jenis_mutasi='KELUAR',
                    jumlah=jumlah,
                    stok_sebelum=stok_sebelum,
                    stok_sesudah=produk.stok,
                    transaksi_detail=detail,
                    keterangan=f'Penjualan - {transaksi.nomor_transaksi}'
                )
            
            elif transaksi.jenis_transaksi == 'PEMBELIAN':
                stok_sebelum = produk.stok
                produk.stok += jumlah
                produk.save()
                
                StokHistory.objects.create(
                    produk=produk,
                    jenis_mutasi='MASUK',
                    jumlah=jumlah,
                    stok_sebelum=stok_sebelum,
                    stok_sesudah=produk.stok,
                    transaksi_detail=detail,
                    keterangan=f'Pembelian - {transaksi.nomor_transaksi}'
                )

        # Simpan total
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