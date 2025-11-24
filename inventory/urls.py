from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import SupplierViewSet, ProdukViewSet, TransaksiViewSet

# Setup Router
router = DefaultRouter()
router.register(r'supplier', SupplierViewSet, basename='supplier')
router.register(r'produk', ProdukViewSet, basename='produk')
router.register(r'transaksi', TransaksiViewSet, basename='transaksi')

urlpatterns = [
    path('', include(router.urls)),
]