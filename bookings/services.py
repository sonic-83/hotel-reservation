from datetime import timedelta
from django.db.models import Sum
from .models import Booking


def maximum_reserved_rooms(room_type, check_in, check_out, exclude_booking_id=None):
    """Return the busiest-night inventory usage for a half-open date interval."""
    peak = 0
    day = check_in
    while day < check_out:
        qs = Booking.objects.filter(
            room_type=room_type,
            status__in=[Booking.Status.PENDING, Booking.Status.CONFIRMED],
            check_in__lte=day,
            check_out__gt=day,
        )
        if exclude_booking_id:
            qs = qs.exclude(pk=exclude_booking_id)
        used = qs.aggregate(total=Sum('rooms_count'))['total'] or 0
        peak = max(peak, used)
        day += timedelta(days=1)
    return peak


def available_room_count(room_type, check_in, check_out, exclude_booking_id=None):
    return max(room_type.quantity - maximum_reserved_rooms(room_type, check_in, check_out, exclude_booking_id), 0)
