# Sahayak Booking Application

Customer-facing booking platform for service management.

## Features
- Service booking for customers
- Real-time availability checking
- Payment integration
- Booking tracking and history
- Customer dashboard

## Tech Stack
- Django 6.0.3
- Python 3.13
- PostgreSQL
- HTML5, CSS3, JavaScript

## Installation

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/sahayak-booking-app.git
cd sahayak-booking-app

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver