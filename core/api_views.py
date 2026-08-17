from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions, viewsets
from rest_framework.decorators import action
from bookings.utils import generate_available_slots
from bookings.models import Booking
from providers.models import ProviderProfile, Category
from services.models import Service
from core.serializers import (
    ProviderProfileSerializer, CategorySerializer, BookingSerializer, ServiceSerializer
)


class AvailableSlotsAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        provider_id = request.query_params.get('provider_id')
        service_id = request.query_params.get('service_id')
        target_date = request.query_params.get('date')

        if not provider_id or not service_id or not target_date:
            return Response(
                {"error": "Missing required query parameters: provider_id, service_id, date."},
                status=status.HTTP_400_BAD_REQUEST
            )

        data = generate_available_slots(provider_id, service_id, target_date)
        return Response(data, status=status.HTTP_200_OK if data.get('available', True) else status.HTTP_200_OK)


class BookingStatusUpdateAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, booking_id):
        try:
            booking = Booking.objects.get(pk=booking_id)
        except Booking.DoesNotExist:
            return Response({"error": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)

        # Check permissions: Provider, Customer (for cancel), or Admin
        user = request.user
        new_status = request.data.get('status')
        reason = request.data.get('reason', '')

        if not new_status or new_status not in Booking.Status.values:
            return Response({"error": "Invalid status value."}, status=status.HTTP_400_BAD_REQUEST)

        # Provider actions: Accept, Reject, Complete, Cancel
        is_owner_provider = hasattr(user, 'provider_profile') and booking.provider == user.provider_profile
        is_customer = booking.customer == user
        is_admin = user.is_platform_admin

        if not (is_owner_provider or is_customer or is_admin):
            return Response({"error": "Permission denied."}, status=status.HTTP_403_FORBIDDEN)

        # Customers can only CANCEL their own pending/confirmed bookings
        if is_customer and not (is_owner_provider or is_admin):
            if new_status != Booking.Status.CANCELLED:
                return Response({"error": "Customers can only cancel bookings."}, status=status.HTTP_403_FORBIDDEN)

        booking.status = new_status
        if reason:
            booking.cancellation_reason = reason
        booking.save()

        return Response({
            "message": f"Booking {booking.reference_code} updated to {booking.get_status_display()}.",
            "booking": BookingSerializer(booking).data
        })


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class ProviderViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ProviderProfile.objects.filter(is_approved=True, is_suspended=False)
    serializer_class = ProviderProfileSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = super().get_queryset()
        category_slug = self.request.query_params.get('category')
        search_query = self.request.query_params.get('search')
        city = self.request.query_params.get('city')

        if category_slug:
            qs = qs.filter(category__slug=category_slug)
        if search_query:
            qs = qs.filter(
                business_name__icontains=search_query
            ) | qs.filter(
                description__icontains=search_query
            ) | qs.filter(
                tagline__icontains=search_query
            )
        if city:
            qs = qs.filter(city__icontains=city)

        return qs
