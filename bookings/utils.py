from datetime import datetime, timedelta, time
from providers.models import ProviderProfile, WorkingHours, BlockedDate
from services.models import Service
from bookings.models import Booking


def generate_available_slots(provider_id, service_id, target_date):
    """
    Computes real-time available booking slots for a given provider, service, and date.
    """
    if isinstance(target_date, str):
        try:
            target_date = datetime.strptime(target_date, '%Y-%m-%d').date()
        except ValueError:
            return {"available": False, "error": "Invalid date format. Use YYYY-MM-DD.", "slots": []}

    today = datetime.now().date()
    if target_date < today:
        return {"available": False, "error": "Cannot select a past date.", "slots": []}

    try:
        provider = ProviderProfile.objects.get(pk=provider_id, is_suspended=False)
    except ProviderProfile.DoesNotExist:
        return {"available": False, "error": "Provider not found or account is suspended.", "slots": []}

    try:
        service = Service.objects.get(pk=service_id, provider=provider, is_active=True)
    except Service.DoesNotExist:
        return {"available": False, "error": "Selected service is not available.", "slots": []}

    # 1. Check if blocked date
    if BlockedDate.objects.filter(provider=provider, date=target_date).exists():
        blocked = BlockedDate.objects.get(provider=provider, date=target_date)
        return {
            "available": False,
            "error": f"Provider is unavailable on {target_date.strftime('%B %d, %Y')} ({blocked.reason or 'Day off'}).",
            "slots": []
        }

    # 2. Get working hours for target date weekday
    weekday = target_date.weekday()  # 0=Monday .. 6=Sunday
    try:
        wh = WorkingHours.objects.get(provider=provider, day_of_week=weekday)
        if wh.is_off:
            return {
                "available": False,
                "error": f"Provider is closed on {target_date.strftime('%A')}s.",
                "slots": []
            }
    except WorkingHours.DoesNotExist:
        return {
            "available": False,
            "error": f"No business hours configured for {target_date.strftime('%A')}.",
            "slots": []
        }

    # 3. Fetch existing pending or confirmed bookings on this date
    existing_bookings = Booking.objects.filter(
        provider=provider,
        booking_date=target_date,
        status__in=[Booking.Status.PENDING, Booking.Status.CONFIRMED]
    )

    duration = timedelta(minutes=service.duration_minutes)
    
    # Standard slot step interval (30 mins or service duration, whichever is smaller)
    step_minutes = 30 if service.duration_minutes >= 30 else service.duration_minutes
    step = timedelta(minutes=step_minutes)

    start_datetime = datetime.combine(target_date, wh.start_time)
    end_datetime = datetime.combine(target_date, wh.end_time)

    slots = []
    current_time = start_datetime

    # If target_date is today, don't show slots in the past
    now_dt = datetime.now()

    while current_time + duration <= end_datetime:
        slot_end_time = current_time + duration
        
        # Check if today and in the past
        is_past = (target_date == today and current_time.time() <= now_dt.time())

        # Check overlap with existing bookings
        overlap = False
        if not is_past:
            for b in existing_bookings:
                b_start = datetime.combine(target_date, b.start_time)
                b_end = datetime.combine(target_date, b.end_time)
                if (current_time < b_end) and (slot_end_time > b_start):
                    overlap = True
                    break

        slots.append({
            "start_time": current_time.strftime("%H:%M"),
            "end_time": slot_end_time.strftime("%H:%M"),
            "display_start": current_time.strftime("%I:%M %p"),
            "display_end": slot_end_time.strftime("%I:%M %p"),
            "is_available": not (is_past or overlap),
            "reason": "Past time" if is_past else ("Booked" if overlap else "Available")
        })

        current_time += step

    return {
        "available": True,
        "date": target_date.strftime('%Y-%m-%d'),
        "formatted_date": target_date.strftime('%A, %B %d, %Y'),
        "working_hours": f"{wh.start_time.strftime('%I:%M %p')} - {wh.end_time.strftime('%I:%M %p')}",
        "slots": slots
    }
