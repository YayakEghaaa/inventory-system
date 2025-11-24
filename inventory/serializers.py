from rest_framework import serializers
from .models import Supplier, Produk, Transaksi, TransaksiDetail


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = '__all__'


class ProdukSerializer(serializers.ModelSerializer):
    supplier_nama = serializers.CharField(source='supplier.nama_supplier', read_only=True)
    
    class Meta:
        model = Produk
        fields = '__all__'
        read_only_fields = ['tanggal_ditambahkan']


class TransaksiDetailSerializer(serializers.ModelSerializer):
    produk_nama = serializers.CharField(source='produk.nama_produk', read_only=True)
    
    class Meta:
        model = TransaksiDetail
        fields = ['id', 'produk', 'produk_nama', 'jumlah', 'harga_satuan', 'subtotal']
        read_only_fields = ['subtotal']


class TransaksiSerializer(serializers.ModelSerializer):
    items = TransaksiDetailSerializer(many=True)
    
    class Meta:
        model = Transaksi
        fields = ['id', 'jenis_transaksi', 'total_keseluruhan', 'tanggal_transaksi', 'keterangan', 'items']
        read_only_fields = ['total_keseluruhan', 'tanggal_transaksi']
    
    def validate(self, data):
        """
        Validasi stok sebelum create transaksi
        """
        jenis_transaksi = data.get('jenis_transaksi')
        items = data.get('items', [])
        
        # Kalau PENJUALAN, cek stok semua item
        if jenis_transaksi == 'PENJUALAN':
            for item in items:
                produk = item['produk']
                jumlah = item['jumlah']
                
                # Cek stok cukup atau tidak
                if produk.stok < jumlah:
                    raise serializers.ValidationError({
                        'error': f'Stok {produk.nama_produk} tidak cukup! '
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