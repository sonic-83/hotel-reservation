
from django.views.generic import (
    CreateView,
    ListView,
    DetailView,
    UpdateView,
    View,
)
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.contrib import messages
from django.db import transaction
from django.core.exceptions import ValidationError
from .services import available_room_count

from hotels.models import HotelAdmin
from rooms.models import RoomType

from .models import Booking
from .forms import BookingForm, BookingStatusForm


# ثبت رزرو توسط کاربر
class BookingCreateView(LoginRequiredMixin, CreateView):

    model = Booking
    form_class = BookingForm
    template_name = 'bookings/booking_create.html'
    success_url = reverse_lazy('bookings:my_bookings')

    def dispatch(self, request, *args, **kwargs):
        self.room_type = get_object_or_404(
            RoomType,
            pk=kwargs['room_type_pk']
        )
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['room_type'] = self.room_type
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['room_type'] = self.room_type
        return context

    def form_valid(self, form):
        with transaction.atomic():
            room_type = RoomType.objects.select_for_update().get(pk=self.room_type.pk)
            start, end = form.cleaned_data['check_in'], form.cleaned_data['check_out']
            count = form.cleaned_data['rooms_count']
            available = available_room_count(room_type, start, end)
            if count > available:
                form.add_error('rooms_count', f'Only {available} room(s) remain for these dates. Please try again.')
                return self.form_invalid(form)
            booking = form.save(commit=False)
            booking.user = self.request.user
            booking.room_type = room_type
            nights = (booking.check_out - booking.check_in).days
            booking.total_price = room_type.price_per_night * nights * booking.rooms_count
            booking.full_clean()
            booking.save()
        messages.success(self.request, 'Your reservation request has been submitted.')
        return redirect(self.success_url)


# مشاهده رزروهای کاربر
class MyBookingListView(LoginRequiredMixin, ListView):

    model = Booking
    template_name = 'bookings/booking_list.html'
    context_object_name = 'bookings'

    def get_queryset(self):
        return Booking.objects.filter(
            user=self.request.user
        )


# مشاهده جزئیات رزرو
class BookingDetailView(LoginRequiredMixin, DetailView):

    model = Booking
    template_name = 'bookings/booking_detail.html'
    context_object_name = 'booking'

    def get_queryset(self):
        return Booking.objects.filter(
            user=self.request.user
        )


# لغو رزرو توسط کاربر
class BookingCancelView(LoginRequiredMixin, View):

    def post(self, request, pk):

        booking = get_object_or_404(
            Booking,
            pk=pk,
            user=request.user
        )

        if booking.status in [
            Booking.Status.PENDING,
            Booking.Status.CONFIRMED,
        ]:
            booking.status = Booking.Status.CANCELLED
            booking.save()

            messages.success(
                request,
                'Your reservation has been cancelled.'
            )

        return redirect('bookings:my_bookings')


# مشاهده رزروهای هتل توسط مدیر هتل
class ManagerBookingListView(LoginRequiredMixin, ListView):

    model = Booking
    template_name = 'bookings/manager_booking_list.html'
    context_object_name = 'bookings'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        self.hotel_admin = get_object_or_404(
            HotelAdmin,
            user=request.user,
            hotel_id=kwargs['hotel_pk'],
            is_active=True
        )

        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):

        return Booking.objects.filter(
            room_type__hotel=self.hotel_admin.hotel
        )


# مشاهده رزروهای تمام هتل‌های تحت مدیریت کاربر
class MyManagedHotelsBookingListView(
    LoginRequiredMixin,
    UserPassesTestMixin,
    ListView
):

    model = Booking
    template_name = 'bookings/manager_booking_list.html'
    context_object_name = 'bookings'

    # بررسی اینکه کاربر حداقل مدیر یک هتل فعال باشد
    def test_func(self):
        return HotelAdmin.objects.filter(
            user=self.request.user,
            is_active=True
        ).exists()

    # نمایش رزروهای تمام هتل‌های تحت مدیریت کاربر
    def get_queryset(self):

        return Booking.objects.filter(
            room_type__hotel__administrators__user=self.request.user,
            room_type__hotel__administrators__is_active=True
        ).select_related(
            'user',
            'room_type',
            'room_type__hotel'
        ).distinct()


# تغییر وضعیت رزرو توسط مدیر هتل
class ManagerBookingStatusUpdateView(
    LoginRequiredMixin,
    UpdateView
):

    model = Booking
    form_class = BookingStatusForm
    template_name = 'bookings/booking_status_update.html'
    pk_url_kwarg = 'pk'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        self.hotel_admin = get_object_or_404(
            HotelAdmin,
            user=request.user,
            hotel_id=kwargs['hotel_pk'],
            is_active=True
        )

        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):

        return Booking.objects.filter(
            room_type__hotel=self.hotel_admin.hotel
        )

    def get_success_url(self):

        return reverse_lazy(
            'bookings:manager_bookings',
            kwargs={'hotel_pk': self.hotel_admin.hotel_id}
        )

    def form_valid(self, form):
        old_status = self.get_object().status
        new_status = form.cleaned_data['status']
        allowed = {
            Booking.Status.PENDING: {Booking.Status.CONFIRMED, Booking.Status.CANCELLED},
            Booking.Status.CONFIRMED: {Booking.Status.COMPLETED, Booking.Status.CANCELLED},
            Booking.Status.CANCELLED: set(),
            Booking.Status.COMPLETED: set(),
        }
        if new_status != old_status and new_status not in allowed[old_status]:
            form.add_error('status', 'This status transition is not allowed.')
            return self.form_invalid(form)
        messages.success(self.request, 'Booking status updated successfully.')
        return super().form_valid(form)
