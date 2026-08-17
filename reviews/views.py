from django.shortcuts import get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from bookings.models import Booking
from reviews.models import Review


@login_required
def create_review_view(request):
    if request.method == 'POST':
        booking_id = request.POST.get('booking_id')
        booking = get_object_or_404(Booking, pk=booking_id, customer=request.user)

        if booking.status != Booking.Status.COMPLETED:
            messages.error(request, "You can only review completed appointments.")
            return redirect('customer_dashboard')

        if hasattr(booking, 'review'):
            messages.info(request, "You have already reviewed this booking.")
            return redirect('customer_dashboard')

        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '').strip()

        if comment:
            Review.objects.create(
                booking=booking,
                customer=request.user,
                provider=booking.provider,
                rating=min(max(rating, 1), 5),
                comment=comment
            )
            messages.success(request, "Thank you for leaving a review!")
        else:
            messages.error(request, "Please enter a comment for your review.")

    return redirect('customer_dashboard')


@login_required
def respond_review_view(request, review_id):
    if not request.user.is_provider:
        return redirect('home')

    provider = request.user.provider_profile
    review = get_object_or_404(Review, pk=review_id, provider=provider)

    if request.method == 'POST':
        response_text = request.POST.get('provider_response', '').strip()
        review.provider_response = response_text
        review.save()
        messages.success(request, "Your response to the review has been published.")

    return redirect('provider_dashboard')
