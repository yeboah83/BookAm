from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter

from core.views import home_view
from accounts.views import user_login, user_register, user_logout
from providers.views import (
    provider_list_view, provider_detail_view, provider_dashboard_view,
    provider_add_service, provider_toggle_service, provider_delete_service,
    provider_update_hours, provider_add_blocked_date, provider_delete_blocked_date,
    provider_update_profile, provider_add_photo, provider_delete_photo
)
from bookings.views import (
    booking_create_view, booking_confirmation_view, customer_dashboard_view,
    customer_cancel_booking
)
from reviews.views import create_review_view, respond_review_view
from core.admin_views import (
    admin_dashboard_view, admin_approve_provider, admin_toggle_suspend_provider,
    admin_add_category, admin_delete_review
)
from core.api_views import (
    AvailableSlotsAPIView, BookingStatusUpdateAPIView, CategoryViewSet, ProviderViewSet
)

router = DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='api-category')
router.register(r'providers-search', ProviderViewSet, basename='api-provider-search')

urlpatterns = [
    path('django-admin/', admin.site.urls),

    # Core & Discovery
    path('', home_view, name='home'),
    path('providers/', provider_list_view, name='provider_list'),
    path('providers/<int:provider_id>/', provider_detail_view, name='provider_detail'),

    # Auth
    path('login/', user_login, name='login'),
    path('register/', user_register, name='register'),
    path('logout/', user_logout, name='logout'),

    # Customer Pages
    path('customer/dashboard/', customer_dashboard_view, name='customer_dashboard'),
    path('bookings/create/', booking_create_view, name='booking_create'),
    path('bookings/confirmation/<str:reference_code>/', booking_confirmation_view, name='booking_confirmation'),
    path('bookings/<int:booking_id>/cancel/', customer_cancel_booking, name='customer_cancel_booking'),
    path('reviews/create/', create_review_view, name='create_review'),

    # Service Provider Portal
    path('provider/dashboard/', provider_dashboard_view, name='provider_dashboard'),
    path('provider/services/add/', provider_add_service, name='provider_add_service'),
    path('provider/services/<int:service_id>/toggle/', provider_toggle_service, name='provider_toggle_service'),
    path('provider/services/<int:service_id>/delete/', provider_delete_service, name='provider_delete_service'),
    path('provider/hours/update/', provider_update_hours, name='provider_update_hours'),
    path('provider/blocked-dates/add/', provider_add_blocked_date, name='provider_add_blocked_date'),
    path('provider/blocked-dates/<int:blocked_id>/delete/', provider_delete_blocked_date, name='provider_delete_blocked_date'),
    path('provider/photos/add/', provider_add_photo, name='provider_add_photo'),
    path('provider/photos/<int:photo_id>/delete/', provider_delete_photo, name='provider_delete_photo'),
    path('provider/profile/update/', provider_update_profile, name='provider_update_profile'),
    path('reviews/<int:review_id>/respond/', respond_review_view, name='respond_review'),

    # Administrator Portal
    path('admin-portal/', admin_dashboard_view, name='admin_dashboard'),
    path('admin-portal/providers/<int:provider_id>/approve/', admin_approve_provider, name='admin_approve_provider'),
    path('admin-portal/providers/<int:provider_id>/suspend/', admin_toggle_suspend_provider, name='admin_toggle_suspend_provider'),
    path('admin-portal/categories/add/', admin_add_category, name='admin_add_category'),
    path('admin-portal/reviews/<int:review_id>/delete/', admin_delete_review, name='admin_delete_review'),

    # REST APIs
    path('api/', include(router.urls)),
    path('api/availability/', AvailableSlotsAPIView.as_view(), name='api_availability'),
    path('api/bookings/<int:booking_id>/status/', BookingStatusUpdateAPIView.as_view(), name='api_booking_status'),
]
