from django.urls import path
from . import views

urlpatterns = [
    path('products/',views.productes, name ='productes' ),
    path('products/<int:pk>/', views.product_detail, name='product_detail'),
    path('register/',views.register_api, name='register_api'),
    path('login/',views.login_api ,name='login_api'),
    path('logout/',views.logout_api ,name='logout_api'),
    path('category/<str:category>/', views.category, name='fruite_category'),
    path('orders/',views.create_order , name='create_order'),
    path('sales_report/',views.generate_sales_report , name='generate_sales_report'),
    path('users/',views.users_list, name='users_list' ),
    path('chackout/', views.chackout_page, name="chackout_page"),
   # path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),   # login → access + refresh
    #path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

