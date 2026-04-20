from django.db import models
from django.conf import settings
import random
import time


# ==================== UNMANAGED MODELS (Read from Management App) ====================

class Category(models.Model):
    """Read-only model for dashboard_category table from management app"""
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField()
    image_data = models.BinaryField(blank=True, null=True)
    image_name = models.CharField(max_length=255, blank=True)
    image_type = models.CharField(max_length=50, blank=True)
    
    class Meta:
        db_table = 'dashboard_category'
        managed = False
        ordering = ['name']
    
    def __str__(self):
        return self.name


class SubCategory(models.Model):
    """Read-only model for dashboard_subcategory table from management app"""
    name = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField()
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='subcategories')
    image_data = models.BinaryField(blank=True, null=True)
    image_name = models.CharField(max_length=255, blank=True)
    image_type = models.CharField(max_length=50, blank=True)
    
    class Meta:
        db_table = 'dashboard_subcategory'
        managed = False
        ordering = ['name']
    
    def __str__(self):
        return f"{self.category.name} - {self.name}"


class RatePlan(models.Model):
    """Read-only model for rate plans from management app"""
    name = models.CharField(max_length=100)
    plan_type = models.CharField(max_length=50, blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    unit = models.CharField(max_length=50, blank=True, null=True)
    min_hours = models.IntegerField(default=1)
    description = models.TextField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    plan_for = models.CharField(max_length=10, blank=True, null=True)
    created_at = models.DateTimeField()
    category = models.ForeignKey('Category', on_delete=models.CASCADE, related_name='rate_plans', db_column='category_id', null=True)
    sub_category = models.ForeignKey('SubCategory', on_delete=models.CASCADE, related_name='rate_plans', db_column='sub_category_id')
    
    class Meta:
        db_table = 'dashboard_rateplan'
        managed = False
        
    
    def __str__(self):
        return f"{self.name} - ₹{self.price}"


# ==================== MANAGED MODELS (Booking App Owns These) ====================

class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('assigned', 'Assigned to Partner'),
        ('in_progress', 'Service In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PAYMENT_STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]
    
    booking_id = models.CharField(max_length=50, unique=True, editable=False, blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True, related_name='bookings')
    
    service_name = models.CharField(max_length=100)
    plan_name = models.CharField(max_length=100, blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    gst = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    
    preferred_date = models.DateField()
    preferred_time = models.CharField(max_length=20)
    
    customer_name = models.CharField(max_length=100)
    customer_phone = models.CharField(max_length=15)
    customer_email = models.EmailField(max_length=100)
    customer_address = models.TextField()
    special_instructions = models.TextField(blank=True, null=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='pending')
    payment_method = models.CharField(max_length=50, blank=True, null=True)
    payment_id = models.CharField(max_length=100, blank=True, null=True)
    
    assigned_partner_id = models.IntegerField(null=True, blank=True)
    assigned_partner_name = models.CharField(max_length=200, blank=True, null=True)
    partner_phone = models.CharField(max_length=15, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'bookings_booking'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['booking_id']),
            models.Index(fields=['status']),
            models.Index(fields=['preferred_date']),
            models.Index(fields=['user']),
        ]
    
    def save(self, *args, **kwargs):
        if not self.booking_id:
            timestamp = str(int(time.time()))[-6:]
            random_num = str(random.randint(100, 999))
            self.booking_id = f"BKG{timestamp}{random_num}"
        
        if not self.total_amount and self.price:
            self.gst = float(self.price) * 0.18
            self.total_amount = float(self.price) + float(self.gst)
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.booking_id} - {self.customer_name} - {self.service_name}"


class BookingStatusHistory(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='status_history')
    old_status = models.CharField(max_length=20, blank=True, null=True)
    new_status = models.CharField(max_length=20)
    changed_by = models.CharField(max_length=100, blank=True, null=True)
    remarks = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['booking']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.booking.booking_id}: {self.old_status or 'New'} → {self.new_status}"

from django.db import models
from django.utils import timezone

class PartnerApplication(models.Model):
    SERVICE_CHOICES = [
        ('Electrician', '⚡ Electrician'),
        ('Plumber', '💧 Plumber'),
        ('Carpenter', '🪚 Carpenter'),
        ('Painter', '🎨 Painter'),
        ('Cleaner', '🧹 Cleaner'),
        ('AC Technician', '❄️ AC Technician'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('reviewed', 'Reviewed'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    # Personal Information
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    dob = models.DateField(null=True, blank=True)
    
    # Login Credentials
    username = models.CharField(max_length=150, unique=True, null=True, blank=True)
    password = models.CharField(max_length=128, null=True, blank=True)  # Store hashed password
    
    # Professional Information
    service_category = models.CharField(max_length=50, choices=SERVICE_CHOICES)
    experience = models.IntegerField()
    skills = models.TextField(blank=True, help_text="Comma-separated skills")
    
    # Location
    address = models.TextField()
    city = models.CharField(max_length=100)
    service_radius = models.IntegerField(default=10)
    latitude = models.DecimalField(max_digits=10, decimal_places=8, null=True, blank=True)
    longitude = models.DecimalField(max_digits=11, decimal_places=8, null=True, blank=True)
    
    # Availability
    work_start = models.TimeField(default='09:00')
    work_end = models.TimeField(default='18:00')
    working_days = models.CharField(max_length=100, blank=True, help_text="Comma-separated days")
    max_jobs_per_day = models.IntegerField(default=5)
    
    # Pricing
    base_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    hourly_rate = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Bank Details
    bank_account_number = models.CharField(max_length=50, blank=True)
    ifsc_code = models.CharField(max_length=20, blank=True)
    upi_id = models.CharField(max_length=100, blank=True)
    
    # Documents (store file paths)
    profile_photo = models.ImageField(upload_to='partners/profile/', blank=True, null=True)
    aadhar_card = models.FileField(upload_to='partners/documents/', blank=True, null=True)
    pan_card = models.FileField(upload_to='partners/documents/', blank=True, null=True)
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_notes = models.TextField(blank=True)
    
    # Availability for booking assignment
    is_active = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    current_jobs = models.IntegerField(default=0)
    
    # Approval tracking
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.IntegerField(null=True, blank=True)
    
    # User relationship
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.full_name} - {self.service_category}"
    
    class Meta:
        db_table = 'bookings_partnerapplication'
        managed = False
        ordering = ['-created_at']
        verbose_name = "Partner Application"
        verbose_name_plural = "Partner Applications"

