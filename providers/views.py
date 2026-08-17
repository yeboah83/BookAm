from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum
from providers.models import ProviderProfile, Category, WorkingHours, BlockedDate, ProviderPhoto
from services.models import Service
from bookings.models import Booking
from reviews.models import Review


from core.views import GHANA_CITIES


def provider_list_view(request):
    categories = Category.objects.all()
    providers = ProviderProfile.objects.filter(is_approved=True, is_suspended=False)

    category_slug = request.GET.get('category', '').strip()
    search_query = request.GET.get('q', '').strip()
    city = request.GET.get('city', '').strip()

    selected_category = None
    if category_slug:
        selected_category = Category.objects.filter(slug=category_slug).first()
        if selected_category:
            providers = providers.filter(category=selected_category)

    if search_query:
        providers = providers.filter(
            Q(business_name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(tagline__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )

    if city:
        providers = providers.filter(city__icontains=city)

    context = {
        'categories': categories,
        'providers': providers,
        'selected_category': selected_category,
        'search_query': search_query,
        'city': city,
        'ghana_cities': GHANA_CITIES,
    }
    return render(request, 'providers/list.html', context)



def provider_detail_view(request, provider_id):
    provider = get_object_or_404(ProviderProfile, pk=provider_id, is_approved=True, is_suspended=False)
    services = provider.services.filter(is_active=True)
    working_hours = provider.working_hours.all()
    gallery_photos = provider.gallery_photos.all()
    reviews = provider.reviews.all().select_related('customer')
    rating_info = provider.rating_summary

    context = {
        'provider': provider,
        'services': services,
        'working_hours': working_hours,
        'gallery_photos': gallery_photos,
        'reviews': reviews,
        'rating_info': rating_info,
    }
    return render(request, 'providers/detail.html', context)


@login_required
def provider_dashboard_view(request):
    if not request.user.is_provider:
        messages.error(request, "Access denied. Provider account required.")
        return redirect('home')

    try:
        provider = request.user.provider_profile
    except ProviderProfile.DoesNotExist:
        messages.error(request, "Provider profile not found.")
        return redirect('home')

    # Earnings & Stats Calculation
    completed_bookings = Booking.objects.filter(provider=provider, status=Booking.Status.COMPLETED)
    total_revenue = completed_bookings.aggregate(Sum('total_price'))['total_price__sum'] or 0.00
    total_bookings = Booking.objects.filter(provider=provider).count()
    pending_bookings = Booking.objects.filter(provider=provider, status=Booking.Status.PENDING).count()
    rating_summary = provider.rating_summary

    # Bookings Filtering
    status_filter = request.GET.get('status', 'ALL')
    bookings_qs = Booking.objects.filter(provider=provider).select_related('customer', 'service')
    if status_filter != 'ALL' and status_filter in Booking.Status.values:
        bookings_qs = bookings_qs.filter(status=status_filter)

    services = provider.services.all()
    working_hours = provider.working_hours.all()
    blocked_dates = provider.blocked_dates.all()
    gallery_photos = provider.gallery_photos.all()
    reviews = provider.reviews.all().select_related('customer')
    categories = Category.objects.all()

    context = {
        'provider': provider,
        'total_revenue': total_revenue,
        'total_bookings': total_bookings,
        'pending_bookings': pending_bookings,
        'rating_summary': rating_summary,
        'bookings': bookings_qs,
        'status_filter': status_filter,
        'services': services,
        'working_hours': working_hours,
        'blocked_dates': blocked_dates,
        'gallery_photos': gallery_photos,
        'reviews': reviews,
        'categories': categories,
    }
    return render(request, 'provider/dashboard.html', context)


@login_required
def provider_add_service(request):
    if not request.user.is_provider:
        return redirect('home')
    provider = request.user.provider_profile

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        duration_minutes = int(request.POST.get('duration_minutes', 60))
        price = float(request.POST.get('price', 0.0))

        if title and price >= 0:
            Service.objects.create(
                provider=provider,
                title=title,
                description=description,
                duration_minutes=duration_minutes,
                price=price
            )
            messages.success(request, f"Service '{title}' added successfully!")
        else:
            messages.error(request, "Please enter a valid title and price.")

    return redirect('provider_dashboard')


@login_required
def provider_toggle_service(request, service_id):
    if not request.user.is_provider:
        return redirect('home')
    provider = request.user.provider_profile
    service = get_object_or_404(Service, pk=service_id, provider=provider)

    service.is_active = not service.is_active
    service.save()
    status_str = "activated" if service.is_active else "deactivated"
    messages.info(request, f"Service '{service.title}' has been {status_str}.")
    return redirect('provider_dashboard')


@login_required
def provider_delete_service(request, service_id):
    if not request.user.is_provider:
        return redirect('home')
    provider = request.user.provider_profile
    service = get_object_or_404(Service, pk=service_id, provider=provider)

    title = service.title
    service.delete()
    messages.success(request, f"Service '{title}' deleted.")
    return redirect('provider_dashboard')


@login_required
def provider_update_hours(request):
    if not request.user.is_provider:
        return redirect('home')
    provider = request.user.provider_profile

    if request.method == 'POST':
        for day in range(7):
            is_off = request.POST.get(f'off_{day}') == 'on'
            start_time = request.POST.get(f'start_{day}', '09:00')
            end_time = request.POST.get(f'end_{day}', '17:00')

            wh, created = WorkingHours.objects.get_or_create(
                provider=provider,
                day_of_week=day,
                defaults={'start_time': start_time, 'end_time': end_time, 'is_off': is_off}
            )
            if not created:
                wh.start_time = start_time
                wh.end_time = end_time
                wh.is_off = is_off
                wh.save()

        messages.success(request, "Working hours updated successfully!")

    return redirect('provider_dashboard')


@login_required
def provider_add_blocked_date(request):
    if not request.user.is_provider:
        return redirect('home')
    provider = request.user.provider_profile

    if request.method == 'POST':
        blocked_date = request.POST.get('date')
        reason = request.POST.get('reason', '').strip()

        if blocked_date:
            BlockedDate.objects.get_or_create(
                provider=provider,
                date=blocked_date,
                defaults={'reason': reason}
            )
            messages.success(request, f"Blocked date {blocked_date} added.")

    return redirect('provider_dashboard')


@login_required
def provider_delete_blocked_date(request, blocked_id):
    if not request.user.is_provider:
        return redirect('home')
    provider = request.user.provider_profile
    bd = get_object_or_404(BlockedDate, pk=blocked_id, provider=provider)
    bd.delete()
    messages.success(request, "Blocked date removed.")
    return redirect('provider_dashboard')


@login_required
def provider_update_profile(request):
    if not request.user.is_provider:
        return redirect('home')
    provider = request.user.provider_profile

    if request.method == 'POST':
        provider.business_name = request.POST.get('business_name', provider.business_name).strip()
        provider.tagline = request.POST.get('tagline', '').strip()
        provider.description = request.POST.get('description', '').strip()
        provider.address = request.POST.get('address', '').strip()
        provider.city = request.POST.get('city', '').strip()
        provider.phone = request.POST.get('phone', '').strip()
        provider.logo_url = request.POST.get('logo_url', '').strip()
        provider.cover_image_url = request.POST.get('cover_image_url', '').strip()

        cat_id = request.POST.get('category_id')
        if cat_id:
            provider.category = Category.objects.filter(pk=cat_id).first()

        provider.save()
        messages.success(request, "Business profile updated successfully!")

    return redirect('provider_dashboard')


@login_required
def provider_add_photo(request):
    if not request.user.is_provider:
        return redirect('home')
    provider = request.user.provider_profile

    if request.method == 'POST':
        image_url = request.POST.get('image_url', '').strip()
        caption = request.POST.get('caption', '').strip()

        if image_url:
            ProviderPhoto.objects.create(
                provider=provider,
                image_url=image_url,
                caption=caption
            )
            messages.success(request, "New work/service photo added to your gallery!")
        else:
            messages.error(request, "Please enter a valid image URL.")

    return redirect('provider_dashboard')


@login_required
def provider_delete_photo(request, photo_id):
    if not request.user.is_provider:
        return redirect('home')
    provider = request.user.provider_profile
    photo = get_object_or_404(ProviderPhoto, pk=photo_id, provider=provider)
    photo.delete()
    messages.success(request, "Photo removed from gallery.")
    return redirect('provider_dashboard')
