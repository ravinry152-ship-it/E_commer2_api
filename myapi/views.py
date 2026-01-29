from urllib import request
from rest_framework.decorators import api_view ,permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAdminUser
from .models import Product,SalesReport, Order ,Chackout
from .serializers import ProductSerializer , OderSerializer , SalesReportSerializer, ChackoutSerializer
from django.contrib.auth.models import User 
from django.contrib.auth import authenticate , login ,logout
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.views.decorators.csrf import csrf_exempt
#=================================ទាញproductទាំងអស់=========================
@api_view(['GET', 'POST'])
def productes(request):
    if request.method == "GET":
        products = Product.objects.all()
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    if request.method == 'POST':
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
#============================Update  and delete product===============================
@api_view(['GET', 'PUT', 'DELETE'])
def product_detail(request, pk):
    try:
        product = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = ProductSerializer(product)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'PUT':
        serializer = ProductSerializer(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        product.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
#=====================================FiltterយកproductតាមCategoty=================
@api_view(["GET"])
def category(request, category):
    if request.method == "GET" :
     products = Product.objects.filter(Category=category)
     serializer = ProductSerializer(products, many=True)
     return Response(serializer.data, status=status.HTTP_200_OK)

#=====================================User Login and Sigup===========================
@api_view(['POST'])
def register_api(request):
    email = request.data.get('email')
    password = request.data.get('password')
    confirm = request.data.get('confirm')

    if not email or not password or not confirm:
        return Response({'error': "Email, password and confirm are required"}, status=status.HTTP_400_BAD_REQUEST)
    
    if password != confirm:
        return Response({'error': "Passwords do not match"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        # បង្កើត User ដោយប្រើ email ជា username
        if User.objects.filter(username=email).exists():
            return Response({'error': "Email already exists"}, status=status.HTTP_400_BAD_REQUEST)
            
        user = User.objects.create_user(username=email, email=email, password=password)
        return Response({
            "message": "Account created successfully",
            "email": user.email,
            "user_id": user.id,
        }, status=status.HTTP_201_CREATED)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
 #===============user login====================================== 
@api_view(['POST']) 
@csrf_exempt   
def login_api(request):
    email = request.data.get('email')
    password = request.data.get('password')
    user = authenticate(request, username=email, password=password)
    
    if user is not None:
        # បើកការ Login សម្រាប់គ្រប់ User ទាំងអស់ (ទាំង Admin និង Standard User)
        login(request, user) 
        
        role = "admin" if user.is_staff else "user"
        return Response({
            "message": "Login successful",
            "email": user.email,
            "user_id": user.id,
            "is_staff": user.is_staff,
            "role": role
        }, status=status.HTTP_200_OK)
    else:
        return Response({
            "error": "Invalid credentials.",
        }, status=status.HTTP_401_UNAUTHORIZED)
#========================================User Logout=====================================
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_api(request):
    logout(request)
    if request.user.is_authenticated:
        # Delete token if using token auth
        logout(request)
        return Response(
            {"message": "Logout successful"},
            status=status.HTTP_200_OK
        )
    return Response(
        {"error": "User not authenticated"},
        status=status.HTTP_401_UNAUTHORIZED
    ) 

#==================================Oder=================================
# =====================Get User===========================================
@api_view(['GET'])
def users_list(request):
    users = User.objects.all()
    data = []

    for user in users:
        data.append({
            'id': user.id,
            'name': user.username,
            'email': user.email,
            'role': 'Admin' if user.is_staff else 'User',
            'status': 'Active' if user.is_active else 'Inactive',
        })
    return Response(data)
@api_view(['GET', 'POST'])
def create_order(request):
    if request.method == 'GET':
        orders = Order.objects.all()
        serializer = OderSerializer(orders, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if request.method == 'POST':
        serializer = OderSerializer(
            data=request.data,
            context={"request": request}
        )

        if serializer.is_valid():
            order = serializer.save()
            return Response(
                OderSerializer(order).data,
                status=status.HTTP_201_CREATED
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
@api_view(['GET'])
def generate_sales_report(request):
    if request.method == 'GET':
        salereport = SalesReport.objects.all()
        serializer = SalesReportSerializer(salereport, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    print(serializer.errors)
    return Response(status=status.HTTP_405_METHOD_NOT_ALLOWED)
# ======================chack out ================================
@api_view(["GET", "POST"])
@permission_classes
def chackout_page(request):
    if request.method == "GET":
        chackout = Chackout.objects.all()
        serializer = ChackoutSerializer(chackout, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    if request.method == "POST":
        # កំណត់ថាត្រូវតែ Login ទើប Checkout បាន
        if not request.user.is_authenticated:
            return Response({"error": "Please login first"}, status=status.HTTP_401_UNAUTHORIZED)
            
        serializer = ChackoutSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


