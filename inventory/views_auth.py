from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django.contrib.auth.models import User
from rest_framework_simplejwt.tokens import RefreshToken


@api_view(['POST'])
@permission_classes([AllowAny])  # Endpoint ini tidak perlu autentikasi
def register(request):
    """
    Endpoint untuk registrasi user baru
    
    Request body:
    {
        "username": "string",
        "email": "string",
        "password": "string",
        "password2": "string"
    }
    """
    username = request.data.get('username')
    email = request.data.get('email')
    password = request.data.get('password')
    password2 = request.data.get('password2')
    
    # Validasi
    if not username or not password:
        return Response({
            'error': 'Username dan password wajib diisi!'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    if password != password2:
        return Response({
            'error': 'Password tidak cocok!'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    if User.objects.filter(username=username).exists():
        return Response({
            'error': 'Username sudah digunakan!'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Buat user baru
    user = User.objects.create_user(
        username=username,
        email=email,
        password=password
    )
    
    # Generate token untuk user baru
    refresh = RefreshToken.for_user(user)
    
    return Response({
        'message': 'Registrasi berhasil!',
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
        },
        'tokens': {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def user_profile(request):
    """
    Endpoint untuk mendapatkan profil user yang sedang login
    (Contoh endpoint yang memerlukan autentikasi)
    """
    user = request.user
    return Response({
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'is_staff': user.is_staff,
    })