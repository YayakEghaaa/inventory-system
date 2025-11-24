from rest_framework import viewsets
from .models import Supplier, Produk, Transaksi
from .serializers import SupplierSerializer, ProdukSerializer, TransaksiSerializer


class SupplierViewSet(viewsets.ModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer


class ProdukViewSet(viewsets.ModelViewSet):
    queryset = Produk.objects.all().select_related('supplier')
    serializer_class = ProdukSerializer


class TransaksiViewSet(viewsets.ModelViewSet):
    queryset = Transaksi.objects.all().prefetch_related('items__produk')
    serializer_class = TransaksiSerializer