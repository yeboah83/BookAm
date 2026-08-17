from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from accounts.models import User
from providers.models import ProviderProfile, Category
from bookings.models import Booking
from reviews.models import Review


@login_required
def admin_dashboard_view(request):
    if not request.user.is_platform_admin:
        messages.error(request, "Access denied. Platform Administrator credentials required.")
        return redirect('home')

    # Global Platform Metrics
    total_users = User.objects.count()
    total_providers = ProviderProfile.objects.count()
    pending_approvals = ProviderProfile.objects.filter(is_approved=False).count()
    total_bookings = Booking.objects.count()
    total_platform_revenue = Booking.objects.filter(status=Booking.Status.COMPLETED).aggregate(Sum('total_price'))['total_price__sum'] or 0.00

    providers_list = ProviderProfile.objects.select_related('user', 'category').all()
    categories_list = Category.objects.all()
    recent_bookings = Booking.objects.select_related('customer', 'provider', 'service').all()[:20]
    all_users = User.objects.all()
    all_reviews = Review.objects.select_related('customer', 'provider').all()

    context = {
        'total_users': total_users,
        'total_providers': total_providers,
        'pending_approvals': pending_approvals,
        'total_bookings': total_bookings,
        'total_platform_revenue': total_platform_revenue,
        'providers_list': providers_list,
        'categories_list': categories_list,
        'recent_bookings': recent_bookings,
        'all_users': all_users,
        'all_reviews': all_reviews,
    }
    return render(request, 'admin_portal/dashboard.html', context)


@login_required
def admin_approve_provider(request, provider_id):
    if not request.user.is_platform_admin:
        return redirect('home')
    provider = get_object_or_404(ProviderProfile, pk=provider_id)
    provider.is_approved = True
    provider.save()
    messages.success(request, f"Provider '{provider.business_name}' has been approved!")
    return redirect('admin_dashboard')


@login_required
def admin_toggle_suspend_provider(request, provider_id):
    if not request.user.is_platform_admin:
        return redirect('home')
    provider = get_object_or_404(ProviderProfile, pk=provider_id)
    provider.is_suspended = not provider.is_suspended
    provider.save()
    status_str = "suspended" if provider.is_suspended else "reinstated"
    messages.info(request, f"Provider '{provider.business_name}' has been {status_str}.")
    return redirect('admin_dashboard')


@login_required
def admin_add_category(request):
    if not request.user.is_platform_admin:
        return redirect('home')

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        slug = request.POST.get('slug', '').strip() or name.lower().replace(' ', '-')
        icon = request.POST.get('icon', 'scissors').strip()
        description = request.POST.get('description', '').strip()

        if name:
            Category.objects.create(name=name, slug=slug, icon=icon, description=description)
            messages.success(request, f"Category '{name}' created successfully.")
        else:
            messages.error(request, "Category name is required.")

    return redirect('admin_dashboard')


@login_required
def admin_delete_review(request, review_id):
    if not request.user.is_platform_admin:
        return redirect('home')
    review = get_object_or_404(Review, pk=review_id)
    review.delete()
    messages.success(request, "Review removed by administrator.")
    return redirect('admin_dashboard')
