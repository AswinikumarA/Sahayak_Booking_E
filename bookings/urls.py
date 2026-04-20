from django.conf import settings
from django.conf.urls.static import static
from django.urls import path , include
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('services/', views.services, name='services'),
    path('services/<str:category_name>/', views.service_subcategory, name='service_subcategory'),
    path('booking/<int:subcategory_id>/', views.booking_page, name='booking_page'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('accounts/partner/register/', views.partner_register, name='partner_register'),
    path('my_bookings/', views.my_bookings, name='my_bookings'),
    path('api/create-booking/', views.create_booking_api, name='create_booking_api'),
    path('booking-success/<str:booking_id>/', views.booking_success, name='booking_success'),
    
]

# Add this to serve media files during development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
