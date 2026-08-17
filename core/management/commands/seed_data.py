import random
from datetime import datetime, timedelta, time
from django.core.management.base import BaseCommand
from django.utils import timezone
from accounts.models import User
from providers.models import Category, ProviderProfile, WorkingHours, BlockedDate, ProviderPhoto
from services.models import Service
from bookings.models import Booking
from reviews.models import Review


class Command(BaseCommand):
    help = "Seeds initial categories, service providers, services, working hours, sample bookings, and reviews."

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING("Seeding system database..."))

        # 1. Categories
        categories_data = [
            {"name": "Barber", "slug": "barber", "icon": "scissors", "description": "Grooming, haircuts, and beard trims."},
            {"name": "Salon", "slug": "salon", "icon": "spa", "description": "Hair styling, manicures, facials, and spa treatments."},
            {"name": "Photographer", "slug": "photographer", "icon": "camera", "description": "Portraits, weddings, commercial, and event photography."},
            {"name": "Consultant", "slug": "consultant", "icon": "user-tie", "description": "Business strategy, legal, financial, and tech consulting."},
            {"name": "Makeup Artist", "slug": "makeup-artist", "icon": "wand-magic-sparkles", "description": "Bridal, editorial, and event makeup styling."},
            {"name": "Tutor", "slug": "tutor", "icon": "graduation-cap", "description": "Academic tutoring, language learning, and test prep."},
            {"name": "Fitness Trainer", "slug": "fitness-trainer", "icon": "dumbbell", "description": "Personal training, workout plans, and nutrition coaching."},
            {"name": "Mechanic", "slug": "mechanic", "icon": "wrench", "description": "Auto diagnostics, maintenance, brake service, and repairs."},
        ]

        categories_dict = {}
        for cdata in categories_data:
            cat, _ = Category.objects.get_or_create(slug=cdata['slug'], defaults=cdata)
            categories_dict[cdata['slug']] = cat

        # 2. Superuser / Admin
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'first_name': 'Platform',
                'last_name': 'Administrator',
                'role': User.Role.ADMIN,
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin_user.set_password('password123')
            admin_user.save()

        # 3. Test Customer
        customer_user, created = User.objects.get_or_create(
            username='customer',
            defaults={
                'email': 'customer@example.com',
                'first_name': 'Alex',
                'last_name': 'Johnson',
                'phone_number': '+1 555-019-2834',
                'role': User.Role.CUSTOMER
            }
        )
        if created:
            customer_user.set_password('password123')
            customer_user.save()

        customer_sarah, created = User.objects.get_or_create(
            username='sarah',
            defaults={
                'email': 'sarah@example.com',
                'first_name': 'Sarah',
                'last_name': 'Miller',
                'phone_number': '+1 555-018-9921',
                'role': User.Role.CUSTOMER
            }
        )
        if created:
            customer_sarah.set_password('password123')
            customer_sarah.save()

        # 4. Providers Setup
        providers_data = [
            {
                "username": "apex_barber",
                "email": "apex@barber.com",
                "first_name": "Marcus",
                "last_name": "Vance",
                "business_name": "Apex Barber Studio",
                "category_slug": "barber",
                "tagline": "Master Haircuts & Traditional Hot Towel Shaves",
                "description": "Apex Barber Studio brings precision haircuts, beard sculpting, and luxury hot towel shaves to modern gentlemen.",
                "address": "404 Market St, Suite 102",
                "city": "Metropolis",
                "phone": "+1 555-234-5678",
                "logo_url": "https://images.unsplash.com/photo-1503951914875-452162b0f3f1?auto=format&fit=crop&w=300&q=80",
                "cover_url": "https://images.unsplash.com/photo-1585747860715-2ba37e788b70?auto=format&fit=crop&w=1000&q=80",
                "services": [
                    {"title": "Signature Haircut & Style", "duration": 45, "price": 40.00, "desc": "Includes hair wash, precision cut, and styling."},
                    {"title": "Beard Sculpting & Trim", "duration": 30, "price": 25.00, "desc": "Line up, hot towel, and beard oil treatment."},
                    {"title": "Executive Full Package", "duration": 60, "price": 60.00, "desc": "Haircut, beard sculpt, and facial treatment."}
                ]
            },
            {
                "username": "glow_salon",
                "email": "info@glowsalon.com",
                "first_name": "Elena",
                "last_name": "Rostova",
                "business_name": "Glow Beauty Salon & Spa",
                "category_slug": "salon",
                "tagline": "Premium Hair Coloring & Rejuvenating Facials",
                "description": "A tranquil beauty sanctuary offering high-end hair styling, gel manicures, and botanical skin facial therapies.",
                "address": "712 Grand Ave",
                "city": "Metropolis",
                "phone": "+1 555-876-5432",
                "logo_url": "https://images.unsplash.com/photo-1560066984-138dadb4c035?auto=format&fit=crop&w=300&q=80",
                "cover_url": "https://images.unsplash.com/photo-1522337360788-8b13dee7a37e?auto=format&fit=crop&w=1000&q=80",
                "services": [
                    {"title": "Balayage & Blowdry", "duration": 120, "price": 150.00, "desc": "Custom hand-painted highlights with nourishing gloss finish."},
                    {"title": "Hydra-Facial Treatment", "duration": 60, "price": 95.00, "desc": "Deep pore cleansing, exfoliation, and hydration infusion."},
                    {"title": "Deluxe Manicure & Pedicure", "duration": 60, "price": 70.00, "desc": "Nail shaping, cuticle care, scrub, and gel polish."}
                ]
            },
            {
                "username": "lumina_photo",
                "email": "hello@luminaphoto.com",
                "first_name": "David",
                "last_name": "Chen",
                "business_name": "Lumina Photography",
                "category_slug": "photographer",
                "tagline": "Capturing Timeless Moments & Portraits",
                "description": "Award-winning portrait and lifestyle photographer specializing in studio headshots, couples, and family sessions.",
                "address": "15 Studio Row",
                "city": "Metropolis",
                "phone": "+1 555-345-6789",
                "logo_url": "https://images.unsplash.com/photo-1554048612-b6a482bc67e5?auto=format&fit=crop&w=300&q=80",
                "cover_url": "https://images.unsplash.com/photo-1492691527719-9d1e07e534b4?auto=format&fit=crop&w=1000&q=80",
                "services": [
                    {"title": "Professional Studio Headshot", "duration": 60, "price": 180.00, "desc": "Includes 3 retouched digital images and high-res files."},
                    {"title": "Family / Couple Outdoor Shoot", "duration": 90, "price": 280.00, "desc": "Location photo shoot with 25 edited digital photos."}
                ]
            },
            {
                "username": "iron_fitness",
                "email": "train@ironpulse.com",
                "first_name": "Chris",
                "last_name": "Evans",
                "business_name": "Iron Pulse Fitness",
                "category_slug": "fitness-trainer",
                "tagline": "Personal Training & Body Transformation",
                "description": "Certified strength and conditioning coach helping clients lose weight, build muscle, and improve athletic performance.",
                "address": "88 Fitness Boulevard",
                "city": "Metropolis",
                "phone": "+1 555-998-1122",
                "logo_url": "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?auto=format&fit=crop&w=300&q=80",
                "cover_url": "https://images.unsplash.com/photo-1517838277536-f5f99be501cd?auto=format&fit=crop&w=1000&q=80",
                "services": [
                    {"title": "1-on-1 Personal Training Session", "duration": 60, "price": 65.00, "desc": "Customized workout session focusing on form and strength."},
                    {"title": "Nutrition & Meal Plan Consult", "duration": 45, "price": 50.00, "desc": "Detailed macro evaluation and tailored nutrition strategy."}
                ]
            },
            {
                "username": "precision_auto",
                "email": "service@precisionauto.com",
                "first_name": "Robert",
                "last_name": "Miller",
                "business_name": "Precision Auto Repairs",
                "category_slug": "mechanic",
                "tagline": "Certified Auto Repair & Engine Diagnostics",
                "description": "Full-service automotive workshop offering computer diagnostics, brake replacements, oil changes, and tune-ups.",
                "address": "502 Industrial Way",
                "city": "Metropolis",
                "phone": "+1 555-443-8877",
                "logo_url": "https://images.unsplash.com/photo-1617814076367-b759c7d7e738?auto=format&fit=crop&w=300&q=80",
                "cover_url": "https://images.unsplash.com/photo-1486006920555-c77dce18193b?auto=format&fit=crop&w=1000&q=80",
                "services": [
                    {"title": "Synthetic Oil Change & Inspection", "duration": 45, "price": 55.00, "desc": "Includes filter replacement and 20-point safety check."},
                    {"title": "Computer Engine Diagnostic", "duration": 60, "price": 85.00, "desc": "Scan error codes and troubleshoot check engine light issues."}
                ]
            }
        ]

        for pdata in providers_data:
            user, created = User.objects.get_or_create(
                username=pdata['username'],
                defaults={
                    'email': pdata['email'],
                    'first_name': pdata['first_name'],
                    'last_name': pdata['last_name'],
                    'role': User.Role.PROVIDER
                }
            )
            if created:
                user.set_password('password123')
                user.save()

            cat = categories_dict.get(pdata['category_slug'])
            profile, _ = ProviderProfile.objects.get_or_create(
                user=user,
                defaults={
                    'business_name': pdata['business_name'],
                    'category': cat,
                    'tagline': pdata['tagline'],
                    'description': pdata['description'],
                    'address': pdata['address'],
                    'city': pdata['city'],
                    'phone': pdata['phone'],
                    'logo_url': pdata['logo_url'],
                    'cover_image_url': pdata['cover_url'],
                    'is_approved': True
                }
            )

            # Set Working Hours (Mon-Sat 9:00 to 17:00, Sun off)
            for day in range(7):
                is_off = (day == 6)  # Sunday off
                WorkingHours.objects.get_or_create(
                    provider=profile,
                    day_of_week=day,
                    defaults={'start_time': '09:00:00', 'end_time': '17:00:00', 'is_off': is_off}
                )

            # Create Services
            services_created = []
            for sdata in pdata['services']:
                service, _ = Service.objects.get_or_create(
                    provider=profile,
                    title=sdata['title'],
                    defaults={
                        'description': sdata['desc'],
                        'duration_minutes': sdata['duration'],
                        'price': sdata['price'],
                        'is_active': True
                    }
                )
                services_created.append(service)

            # Seed sample portfolio photos for Apex Barber Studio
            if pdata['username'] == 'apex_barber':
                ProviderPhoto.objects.get_or_create(
                    provider=profile,
                    image_url="https://images.unsplash.com/photo-1503951914875-452162b0f3f1?auto=format&fit=crop&w=600&q=80",
                    defaults={'caption': 'Classic Low Fade & Styling'}
                )
                ProviderPhoto.objects.get_or_create(
                    provider=profile,
                    image_url="https://images.unsplash.com/photo-1621605815971-fbc98d665033?auto=format&fit=crop&w=600&q=80",
                    defaults={'caption': 'Beard Sculpting & Hot Towel Treatment'}
                )

            # Seed sample portfolio photos for Glow Salon
            if pdata['username'] == 'glow_salon':
                ProviderPhoto.objects.get_or_create(
                    provider=profile,
                    image_url="https://images.unsplash.com/photo-1560066984-138dadb4c035?auto=format&fit=crop&w=600&q=80",
                    defaults={'caption': 'Balayage Hair Highlight Styling'}
                )

            # Seed sample bookings & reviews for Apex Barber Studio & Glow Salon
            if pdata['username'] == 'apex_barber' and services_created:
                target_service = services_created[0]
                today = timezone.now().date()
                
                # Completed Booking
                b1, created_b1 = Booking.objects.get_or_create(
                    reference_code='BK-DEMO001',
                    defaults={
                        'customer': customer_user,
                        'provider': profile,
                        'service': target_service,
                        'booking_date': today - timedelta(days=2),
                        'start_time': '10:00:00',
                        'end_time': '10:45:00',
                        'total_price': target_service.price,
                        'status': Booking.Status.COMPLETED,
                        'customer_notes': 'Please keep top longer.'
                    }
                )
                if created_b1:
                    Review.objects.get_or_create(
                        booking=b1,
                        customer=customer_user,
                        provider=profile,
                        defaults={
                            'rating': 5,
                            'comment': 'Best haircut in town! Marcus was super professional and friendly.',
                            'provider_response': 'Thanks Alex! Appreciate your support and see you next time.'
                        }
                    )

                # Confirmed Upcoming Booking
                Booking.objects.get_or_create(
                    reference_code='BK-DEMO002',
                    defaults={
                        'customer': customer_sarah,
                        'provider': profile,
                        'service': target_service,
                        'booking_date': today + timedelta(days=1),
                        'start_time': '14:00:00',
                        'end_time': '14:45:00',
                        'total_price': target_service.price,
                        'status': Booking.Status.CONFIRMED,
                        'customer_notes': 'Appointment for my husband.'
                    }
                )

        self.stdout.write(self.style.SUCCESS("Database seeded successfully!"))
        self.stdout.write(self.style.SUCCESS("Demo Login Credentials:"))
        self.stdout.write(self.style.SUCCESS("  Customer: customer@example.com / password123"))
        self.stdout.write(self.style.SUCCESS("  Provider: apex@barber.com / password123"))
        self.stdout.write(self.style.SUCCESS("  Admin:    admin@example.com / password123"))
