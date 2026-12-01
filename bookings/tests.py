from datetime import date
from decimal import Decimal
from django.test import TestCase
from accounts.models import User
from hotels.models import Hotel
from rooms.models import RoomType
from .models import Booking
from .services import available_room_count


class RoomAvailabilityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='guest', email='guest@example.com', password='test-password-123')
        self.hotel = Hotel.objects.create(name='Test House', city='Tabriz', address='Central Tabriz')
        self.room = RoomType.objects.create(hotel=self.hotel, title='Deluxe', capacity=2, price_per_night=Decimal('100'), quantity=5)

    def make_booking(self, start, end, rooms, status=Booking.Status.CONFIRMED):
        return Booking.objects.create(user=self.user, room_type=self.room, check_in=start, check_out=end, guests=2, rooms_count=rooms, total_price=Decimal('100'), status=status)

    def test_availability_uses_peak_night_not_sum_of_all_overlaps(self):
        self.make_booking(date(2030, 5, 1), date(2030, 5, 2), 4)
        self.make_booking(date(2030, 5, 2), date(2030, 5, 3), 4)
        self.assertEqual(available_room_count(self.room, date(2030, 5, 1), date(2030, 5, 3)), 1)

    def test_cancelled_reservations_do_not_reduce_inventory(self):
        self.make_booking(date(2030, 5, 1), date(2030, 5, 3), 5, Booking.Status.CANCELLED)
        self.assertEqual(available_room_count(self.room, date(2030, 5, 1), date(2030, 5, 3)), 5)
