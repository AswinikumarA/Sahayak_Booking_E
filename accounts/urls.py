from django.urls import path
from . import views

urlpatterns = [
    path('api/login/', views.login_api, name='api_login'),
    path('api/register/', views.register_api, name='api_register'),
    path('api/profile/', views.profile_api, name='api_profile'),
    path('api/logout/', views.logout_api, name='api_logout'),
]
