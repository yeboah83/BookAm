from datetime import datetime, timedelta, time
from django.test import TestCase
from accounts.models import User
from providers.models import Category, ProviderProfile, WorkingHours, BlockedDate
from services.models import Service
from bookings.models import Booking
from bookings.utils import generate_available_slots


class OnlineBookingPlatformTests(TestCase):
    def setUp(self):
        # Create Category
        self.category = Category.objects.create(name="Barber", slug="barber")

        # Create Customer
        self.customer = User.objects.create_user(
            username="testcustomer",
            email="cust@test.com",
            password="password123",
            role=User.Role.CUSTOMER
        )

        # Create Provider User & Profile
        self.provider_user = User.objects.create_user(
            username="testbarber",
            email="barber@test.com",
            password="password123",
            role=User.Role.PROVIDER
        )
        self.provider = ProviderProfile.objects.create(
            user=self.provider_user,
            business_name="Test Barber Shop",
            category=self.category,
            city="Metropolis",
            is_approved=True
        )

        # Create Working Hours (Mon-Sun 9am-5pm)
        for day in range(7):
            WorkingHours.objects.create(
                provider=self.provider,
                day_of_week=day,
                start_time=time(9, 0),
                end_time=time(17, 0),
                is_off=False
            )

        # Create Service (60 mins, $50)
        self.service = Service.objects.create(
            provider=self.provider,
            title="Haircut & Beard Trim",
            duration_minutes=60,
            price=50.00,
            is_active=True
        )

    def test_user_role_properties(self):
        self.assertTrue(self.customer.is_customer)
        self.assertFalse(self.customer.is_provider)
        self.assertTrue(self.provider_user.is_provider)

    def test_booking_creation_generates_ref_code(self):
        tomorrow = datetime.now().date() + timedelta(days=1)
        booking = Booking.objects.create(
            customer=self.customer,
            provider=self.provider,
            service=self.service,
            booking_date=tomorrow,
            start_time=time(10, 0),
            end_time=time(11, 0),
            total_price=50.00,
            status=Booking.Status.PENDING
        )
        self.assertTrue(booking.reference_code.startswith("BK-"))
        self.assertEqual(booking.status, Booking.Status.PENDING)

    def test_slot_availability_generation(self):
        future_date = datetime.now().date() + timedelta(days=2)
        res = generate_available_slots(self.provider.id, self.service.id, future_date.strftime('%Y-%m-%d'))
        
        self.assertTrue(res['available'])
        self.assertGreater(len(res['slots']), 0)

        # Book 10:00 AM to 11:00 AM slot
        Booking.objects.create(
            customer=self.customer,
            provider=self.provider,
            service=self.service,
            booking_date=future_date,
            start_time=time(10, 0),
            end_time=time(11, 0),
            total_price=50.00,
            status=Booking.Status.CONFIRMED
        )

        res_after = generate_available_slots(self.provider.id, self.service.id, future_date.strftime('%Y-%m-%d'))
        slot_10am = next((s for s in res_after['slots'] if s['start_time'] == '10:00'), None)
        self.assertIsNotNone(slot_10am)
        self.assertFalse(slot_10am['is_available'])
        self.assertEqual(slot_10am['reason'], 'Booked')

    def test_blocked_date_prevents_slots(self):
        future_date = datetime.now().date() + timedelta(days=3)
        BlockedDate.objects.create(provider=self.provider, date=future_date, reason="Vacation")

        res = generate_available_slots(self.provider.id, self.service.id, future_date.strftime('%Y-%m-%d'))
        self.assertFalse(res['available'])
        self.assertIn("unavailable", res['error'].lower())
