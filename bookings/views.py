from datetime import datetime, timedelta
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from providers.models import ProviderProfile
from services.models import Service
from bookings.models import Booking


@login_required
def booking_create_view(request):
    if request.method == 'POST':
        provider_id = request.POST.get('provider_id')
        service_id = request.POST.get('service_id')
        date_str = request.POST.get('date')
        start_time_str = request.POST.get('start_time')
        notes = request.POST.get('notes', '').strip()

        if not (provider_id and service_id and date_str and start_time_str):
            messages.error(request, "Please select a service, date, and available time slot.")
            return redirect(request.META.get('HTTP_REFERER', 'home'))

        provider = get_object_or_404(ProviderProfile, pk=provider_id, is_approved=True, is_suspended=False)
        service = get_object_or_404(Service, pk=service_id, provider=provider, is_active=True)

        try:
            booking_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            start_time = datetime.strptime(start_time_str, '%H:%M').time()
        except ValueError:
            messages.error(request, "Invalid date or time format.")
            return redirect(request.META.get('HTTP_REFERER', 'home'))

        # Calculate end_time
        start_dt = datetime.combine(booking_date, start_time)
        end_dt = start_dt + timedelta(minutes=service.duration_minutes)
        end_time = end_dt.time()

        # Double check for collision
        collision = Booking.objects.filter(
            provider=provider,
            booking_date=booking_date,
            status__in=[Booking.Status.PENDING, Booking.Status.CONFIRMED],
            start_time__lt=end_time,
            end_time__gt=start_time
        ).exists()

        if collision:
            messages.error(request, "Sorry, this time slot was just booked by someone else. Please choose another slot.")
            return redirect(request.META.get('HTTP_REFERER', 'home'))

        booking = Booking.objects.create(
            customer=request.user,
            provider=provider,
            service=service,
            booking_date=booking_date,
            start_time=start_time,
            end_time=end_time,
            total_price=service.price,
            status=Booking.Status.PENDING,
            customer_notes=notes
        )

        messages.success(request, f"Booking request submitted successfully! Reference Code: {booking.reference_code}")
        return redirect('booking_confirmation', reference_code=booking.reference_code)

    return redirect('home')


@login_required
def booking_confirmation_view(request, reference_code):
    booking = get_object_or_404(Booking, reference_code=reference_code)
    # Check permissions
    if not (booking.customer == request.user or (hasattr(request.user, 'provider_profile') and booking.provider == request.user.provider_profile) or request.user.is_platform_admin):
        messages.error(request, "Permission denied.")
        return redirect('home')

    return render(request, 'bookings/confirmation.html', {'booking': booking})


@login_required
def customer_dashboard_view(request):
    if request.user.is_provider:
        return redirect('provider_dashboard')
    elif request.user.is_platform_admin:
        return redirect('admin_dashboard')

    all_bookings = Booking.objects.filter(customer=request.user).select_related('provider', 'service', 'review')
    
    upcoming_bookings = all_bookings.filter(status__in=[Booking.Status.PENDING, Booking.Status.CONFIRMED])
    completed_bookings = all_bookings.filter(status=Booking.Status.COMPLETED)
    cancelled_bookings = all_bookings.filter(status__in=[Booking.Status.CANCELLED, Booking.Status.REJECTED])

    context = {
        'upcoming_bookings': upcoming_bookings,
        'completed_bookings': completed_bookings,
        'cancelled_bookings': cancelled_bookings,
        'total_bookings_count': all_bookings.count(),
    }
    return render(request, 'customer/dashboard.html', context)


@login_required
def customer_cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, pk=booking_id, customer=request.user)
    if booking.status in [Booking.Status.PENDING, Booking.Status.CONFIRMED]:
        booking.status = Booking.Status.CANCELLED
        booking.cancellation_reason = request.POST.get('reason', 'Cancelled by customer.')
        booking.save()
        messages.success(request, f"Booking {booking.reference_code} has been cancelled.")
    else:
        messages.error(request, "This booking cannot be cancelled.")
    return redirect('customer_dashboard')
