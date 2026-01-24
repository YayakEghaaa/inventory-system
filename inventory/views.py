from rest_framework import viewsets
from .models import Supplier, Produk, Transaksi, Customer, Kategori
from .serializers import SupplierSerializer, ProdukSerializer, TransaksiSerializer, CustomerSerializer, KategoriSerializer

# ============================================
# SUPPLIER VIEWSET
# ============================================
class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer

# ============================================
# PRODUK VIEWSET
# ============================================
class ProdukViewSet(viewsets.ModelViewSet):
    queryset = Produk.objects.all().select_related('supplier')
    serializer_class = ProdukSerializer

# ============================================
# TRANSAKSI VIEWSET
# ============================================
class TransaksiViewSet(viewsets.ModelViewSet):
    queryset = Transaksi.objects.all().prefetch_related('items__produk')
    serializer_class = TransaksiSerializer
    
# ============================================
# CUSTOMER VIEWSET
# ============================================
class CustomerViewSet(viewsets.ModelViewSet):
    queryset = Customer.objects.all()
    serializer_class = CustomerSerializer

# ============================================
# KATEGORI VIEWSET
# ============================================
class KategoriViewSet(viewsets.ModelViewSet):
    queryset = Kategori.objects.all()
    serializer_class = KategoriSerializer    
