from django.shortcuts import render
from providers.models import Category, ProviderProfile
from bookings.models import Booking
from accounts.models import User

GHANA_CITIES = [
    'Accra', 'Kumasi', 'Tamale', 'Takoradi', 'Tema', 'Cape Coast',
    'Sunyani', 'Koforidua', 'Ho', 'Wa', 'Bolgatanga', 'Techiman',
    'Obuasi', 'Winneba', 'Kasoa', 'Madina', 'Ashaiman', 'Tarkwa'
]


def home_view(request):
    categories = Category.objects.all()
    featured_providers = ProviderProfile.objects.filter(
        is_approved=True,
        is_suspended=False
    ).select_related('category', 'user')[:6]

    total_providers = ProviderProfile.objects.filter(is_approved=True, is_suspended=False).count()
    total_bookings = Booking.objects.count()
    total_customers = User.objects.filter(role=User.Role.CUSTOMER).count()

    context = {
        'categories': categories,
        'featured_providers': featured_providers,
        'total_providers': total_providers,
        'total_bookings': total_bookings,
        'total_customers': total_customers,
        'ghana_cities': GHANA_CITIES,
    }
    return render(request, 'home.html', context)

