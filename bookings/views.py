from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.conf import settings
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.utils import timezone
#from .models import Booking, Category, SubCategory, RatePlan, PartnerApplication, CorporatePartnerApplication
from .models import Booking, Category, SubCategory, RatePlan, PartnerApplication
import json
import os


# ==================== CORE PAGE VIEWS ====================

def home(request):
    """Home page view"""
    return render(request, 'booking_pages/home.html')


def about(request):
    """About page view"""
    return render(request, 'booking_pages/about.html')


def contact(request):
    """Contact page view"""
    return render(request, 'booking_pages/contact.html')


# ==================== PARTNER REGISTRATION VIEWS ====================

def partner_register(request):
    """Partner Registration View - Handles both Solo and Corporate"""
    
    if request.method == 'POST':
        partner_type = request.POST.get('partner_type', 'solo')
        
        try:
            if partner_type == 'solo':
                # ==================== SOLO PARTNER ====================
                full_name = request.POST.get('full_name', '').strip()
                email = request.POST.get('email', '').strip()
                phone = request.POST.get('phone', '').strip()
                dob = request.POST.get('dob', '') or None
                username = request.POST.get('username', '').strip()
                password = request.POST.get('password', '')
                
                service_category = request.POST.get('service_category', '')
                experience = request.POST.get('experience', 0)
                skills = request.POST.getlist('skills')
                
                address = request.POST.get('address', '').strip()
                city = request.POST.get('city', '').strip()
                service_radius = request.POST.get('service_radius', 10)
                
                work_start = request.POST.get('work_start', '09:00')
                work_end = request.POST.get('work_end', '18:00')
                working_days = request.POST.getlist('working_days')
                max_jobs = request.POST.get('max_jobs', 5)
                
                base_charge = request.POST.get('base_charge', 0)
                hourly_rate = request.POST.get('hourly_rate', 0)
                
                bank_account = request.POST.get('bank_account', '').strip()
                ifsc = request.POST.get('ifsc', '').strip()
                upi_id = request.POST.get('upi_id', '').strip()
                
                # File uploads
                profile_photo = request.FILES.get('profile_photo')
                aadhar_card = request.FILES.get('aadhar_card')
                pan_card = request.FILES.get('pan_card')
                
                # Save to database
                application = PartnerApplication.objects.create(
                    full_name=full_name,
                    email=email,
                    phone=phone,
                    dob=dob,
                    username=username,
                    password=make_password(password),
                    service_category=service_category,
                    experience=experience,
                    skills=', '.join(skills),
                    address=address,
                    city=city,
                    service_radius=service_radius,
                    work_start=work_start,
                    work_end=work_end,
                    working_days=', '.join(working_days),
                    max_jobs_per_day=max_jobs,
                    base_charge=base_charge or 0,
                    hourly_rate=hourly_rate or 0,
                    bank_account_number=bank_account,
                    ifsc_code=ifsc,
                    upi_id=upi_id,
                    profile_photo=profile_photo,
                    aadhar_card=aadhar_card,
                    pan_card=pan_card,
                    status='pending'
                )
                
                messages.success(request, '✅ Solo partner application submitted successfully!')
                
            elif partner_type == 'corporate':
                # ==================== CORPORATE PARTNER ====================
                # Company Information
                company_name = request.POST.get('company_name', '').strip()
                company_email = request.POST.get('company_email', '').strip()
                company_phone = request.POST.get('company_phone', '').strip()
                gst_number = request.POST.get('gst_number', '').strip()
                company_pan = request.POST.get('company_pan', '').strip()
                year_estd = request.POST.get('year_estd', '') or None
                
                # Authorized Person
                auth_person_name = request.POST.get('auth_person_name', '').strip()
                designation = request.POST.get('designation', '')
                auth_phone = request.POST.get('auth_phone', '').strip()
                auth_email = request.POST.get('auth_email', '').strip()
                
                # Login Credentials
                username = request.POST.get('username', '').strip()
                password = request.POST.get('password', '')
                
                # Business Services
                service_categories = request.POST.getlist('service_categories')
                employee_count = request.POST.get('employee_count', 0)
                license_number = request.POST.get('license_number', '').strip()
                service_areas = request.POST.getlist('service_areas')
                
                # Location
                office_address = request.POST.get('office_address', '').strip()
                city = request.POST.get('city', '').strip()
                branches = request.POST.get('branches', '').strip()
                service_radius = request.POST.get('service_radius', 20)
                
                # Business Hours
                work_start = request.POST.get('work_start', '09:00')
                work_end = request.POST.get('work_end', '18:00')
                working_days = request.POST.getlist('working_days')
                available_staff = request.POST.get('available_staff', 5)
                
                # Pricing
                base_charge = request.POST.get('base_charge', 0)
                bulk_discount = request.POST.get('bulk_discount', 0)
                
                # Bank Details
                account_holder = request.POST.get('account_holder', '').strip()
                bank_account = request.POST.get('bank_account', '').strip()
                ifsc = request.POST.get('ifsc', '').strip()
                upi_id = request.POST.get('upi_id', '').strip()
                
                # File uploads
                company_logo = request.FILES.get('company_logo')
                gst_certificate = request.FILES.get('gst_certificate')
                company_pan_file = request.FILES.get('company_pan_file')
                incorporation_cert = request.FILES.get('incorporation_cert')
                auth_id_proof = request.FILES.get('auth_id_proof')
                
                # Save to database
                application = CorporatePartnerApplication.objects.create(
                    company_name=company_name,
                    company_email=company_email,
                    company_phone=company_phone,
                    gst_number=gst_number,
                    company_pan=company_pan,
                    year_estd=year_estd,
                    auth_person_name=auth_person_name,
                    designation=designation,
                    auth_phone=auth_phone,
                    auth_email=auth_email,
                    username=username,
                    password=make_password(password),
                    service_categories=','.join(service_categories),
                    employee_count=employee_count,
                    license_number=license_number,
                    service_areas=','.join(service_areas),
                    office_address=office_address,
                    city=city,
                    branches=branches,
                    service_radius=service_radius,
                    work_start=work_start,
                    work_end=work_end,
                    working_days=','.join(working_days),
                    available_staff=available_staff,
                    base_charge=base_charge or 0,
                    bulk_discount=bulk_discount or 0,
                    account_holder=account_holder,
                    bank_account_number=bank_account,
                    ifsc_code=ifsc,
                    upi_id=upi_id,
                    company_logo=company_logo,
                    gst_certificate=gst_certificate,
                    company_pan_file=company_pan_file,
                    incorporation_cert=incorporation_cert,
                    auth_id_proof=auth_id_proof,
                    status='pending'
                )
                
                messages.success(request, '✅ Corporate partner application submitted successfully!')
            
            return redirect('home')
            
        except Exception as e:
            print(f"Error: {str(e)}")
            messages.error(request, f'❌ Error: {str(e)}')
            return redirect('partner_register')
    
    return render(request, 'accounts/partner_register.html')


def partner_success(request):
    """Partner Registration Success Page"""
    return render(request, 'accounts/partner_success.html')


# ==================== SERVICE RELATED VIEWS ====================

def services(request):
    """Display all categories from management app"""
    categories = Category.objects.filter(is_active=True)
    context = {'categories': categories}
    return render(request, 'services/services.html', context)


def service_subcategory(request, category_name):
    """Display subcategories for selected category"""
    category = get_object_or_404(Category, name__iexact=category_name, is_active=True)
    subcategories = SubCategory.objects.filter(category=category, is_active=True)
    
    context = {
        'category': category,
        'category_name': category_name.lower(),
        'category_display': category.name,
        'subcategories': subcategories,
    }
    return render(request, 'services/service_subcategory.html', context)


def booking_page(request, subcategory_id):
    """Display booking page for selected subcategory"""
    subcategory = get_object_or_404(SubCategory, id=subcategory_id, is_active=True)
    category = subcategory.category
    rate_plans = RatePlan.objects.filter(sub_category=subcategory, is_active=True)
    
    context = {
        'subcategory': subcategory,
        'category': category,
        'service_name': subcategory.name,
        'rate_plans': rate_plans,
        'service_duration': '1 hour',
    }
    return render(request, 'services/booking_page.html', context)


# ==================== BOOKING MANAGEMENT VIEWS ====================

@login_required(login_url='/login/')
def my_bookings(request):
    """Display all bookings for the logged-in user"""
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    
    context = {
        'bookings': bookings,
        'total_bookings': bookings.count(),
    }
    return render(request, 'services/my_bookings.html', context)


def booking_success(request, booking_id):
    """Booking success/confirmation page"""
    booking = get_object_or_404(Booking, booking_id=booking_id)
    return render(request, 'services/booking_success.html', {'booking': booking})


# ==================== API / AJAX VIEWS ====================

@csrf_exempt
def create_booking_api(request):
    """API endpoint to create booking via AJAX"""
    if request.method != 'POST':
        return JsonResponse({'status': 'error', 'message': 'Invalid request method'})
    
    try:
        data = json.loads(request.body)
        
        price = float(data.get('price', 0))
        gst = data.get('gst') or (price * 0.18)
        total_amount = data.get('total_amount') or (price + gst)
        
        booking = Booking.objects.create(
            user=request.user if request.user.is_authenticated else None,
            service_name=data.get('service_name'),
            plan_name=data.get('plan_name', ''),
            price=price,
            gst=gst,
            total_amount=total_amount,
            preferred_date=data.get('preferred_date'),
            preferred_time=data.get('preferred_time'),
            customer_name=data.get('customer_name'),
            customer_phone=data.get('customer_phone'),
            customer_email=data.get('customer_email'),
            customer_address=data.get('customer_address'),
            special_instructions=data.get('special_instructions', '')
        )
        
        return JsonResponse({
            'status': 'success',
            'booking_id': booking.booking_id,
            'message': 'Booking created successfully'
        })
        
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)})


# ==================== HELPER FUNCTIONS ====================

def make_password(password):
    """Hash password for storage"""
    from django.contrib.auth.hashers import make_password as hash_password
    return hash_password(password)