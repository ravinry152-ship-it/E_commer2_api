from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from rest_framework.authtoken.models import Token  # If you want to use token authentication

@api_view(['POST'])
def register_api(request):
    """
    User registration API endpoint
    """
    if request.method == "POST":
        username = request.data.get("username")
        password = request.data.get("password")
        
        # Validate input
        if not username or not password:
            return Response(
                {"error": "Username and password are required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check if username already exists
        if User.objects.filter(username=username).exists():
            return Response(
                {"error": "Username already exists"},
                status=status.HTTP_409_CONFLICT
            )
        
        # Create user
        try:
            user = User.objects.create_user(username=username, password=password)
            
            # Optionally create token for immediate authentication
            token, created = Token.objects.get_or_create(user=user)
            
            return Response({
                "message": "Account created successfully",
                "username": user.username,
                "user_id": user.id,
                "token": token.key  # Optional: return authentication token
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response(
                {"error": f"Registration failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

# Also update your login/logout to API views
@api_view(['POST'])
def login_api(request):
    """
    User login API endpoint
    """
    username = request.data.get("username")
    password = request.data.get("password")
    
    user = authenticate(request, username=username, password=password)
    
    if user is not None:
        login(request, user)
        token, created = Token.objects.get_or_create(user=user)
        return Response({
            "message": "Login successful",
            "username": user.username,
            "user_id": user.id,
            "token": token.key
        }, status=status.HTTP_200_OK)
    else:
        return Response(
            {"error": "Invalid credentials"},
            status=status.HTTP_401_UNAUTHORIZED
        )

@api_view(['POST'])
def logout_api(request):
    """
    User logout API endpoint
    """
    if request.user.is_authenticated:
        # Delete token if using token auth
        Token.objects.filter(user=request.user).delete()
        logout(request)
        return Response(
            {"message": "Logout successful"},
            status=status.HTTP_200_OK
        )
    return Response(
        {"error": "User not authenticated"},
        status=status.HTTP_401_UNAUTHORIZED
    )