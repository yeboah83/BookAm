from rest_framework import serializers
from accounts.models import User
from providers.models import Category, ProviderProfile, WorkingHours, BlockedDate, ProviderPhoto
from services.models import Service
from bookings.models import Booking
from reviews.models import Review


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'phone_number', 'role', 'profile_picture', 'bio']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'icon', 'description']


class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields = ['id', 'provider', 'title', 'description', 'duration_minutes', 'price', 'is_active']


class ProviderPhotoSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProviderPhoto
        fields = ['id', 'image_url', 'caption']


class WorkingHoursSerializer(serializers.ModelSerializer):
    day_name = serializers.CharField(source='get_day_of_week_display', read_only=True)

    class Meta:
        model = WorkingHours
        fields = ['id', 'day_of_week', 'day_name', 'start_time', 'end_time', 'is_off']


class BlockedDateSerializer(serializers.ModelSerializer):
    class Meta:
        model = BlockedDate
        fields = ['id', 'date', 'reason']


class ProviderProfileSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    services = ServiceSerializer(many=True, read_only=True)
    rating_summary = serializers.ReadOnlyField()

    class Meta:
        model = ProviderProfile
        fields = [
            'id', 'business_name', 'category', 'tagline', 'description', 
            'address', 'city', 'phone', 'logo_url', 'cover_image_url', 
            'is_approved', 'is_suspended', 'rating_summary', 'services'
        ]


class BookingSerializer(serializers.ModelSerializer):
    customer_name = serializers.SerializerMethodField()
    provider_name = serializers.CharField(source='provider.business_name', read_only=True)
    service_title = serializers.CharField(source='service.title', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id', 'reference_code', 'customer', 'customer_name', 'provider', 
            'provider_name', 'service', 'service_title', 'booking_date', 
            'start_time', 'end_time', 'total_price', 'status', 'status_display', 
            'customer_notes', 'cancellation_reason', 'created_at'
        ]

    def get_customer_name(self, obj):
        return obj.customer.get_full_name() or obj.customer.username


class ReviewSerializer(serializers.ModelSerializer):
    customer_name = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = ['id', 'booking', 'customer', 'customer_name', 'provider', 'rating', 'comment', 'provider_response', 'created_at']

    def get_customer_name(self, obj):
        return obj.customer.get_full_name() or obj.customer.username
