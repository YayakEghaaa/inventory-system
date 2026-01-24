from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SupplierViewSet, 
    ProdukViewSet, 
    TransaksiViewSet, 
    CustomerViewSet, 
    KategoriViewSet
)
from .views_auth import register, user_profile

# Setup Router
router = DefaultRouter()
router.register(r'supplier', SupplierViewSet, basename='supplier')
router.register(r'produk', ProdukViewSet, basename='produk')
router.register(r'transaksi', TransaksiViewSet, basename='transaksi')
router.register(r'customer', CustomerViewSet, basename='customer')
router.register(r'kategori', KategoriViewSet, basename='kategori')

urlpatterns = [
    # Router URLs (CRUD endpoints)
    path('', include(router.urls)),
    
    # Auth endpoints
    path('auth/register/', register, name='register'),
    path('auth/profile/', user_profile, name='user-profile'),
]