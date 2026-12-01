
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView
)
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.utils import timezone
from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.views.generic import DeleteView
from django.urls import reverse
from .forms import HotelProfileForm, HotelImageForm

from .models import Hotel, HotelAdmin, HotelRegistrationRequest, HotelImage

from .forms import (
    HotelRegistrationRequestForm,
    HotelRegistrationReviewForm,
    HotelSearchForm
)



# نمایش فهرست هتل ها
class HotelListView(ListView):
    model = Hotel
    template_name = 'hotels/hotel_list.html'
    context_object_name = 'hotels'
    ordering = ['city', 'name']

    def get_queryset(self):
        from bookings.services import available_room_count
        self.search_form = HotelSearchForm(self.request.GET or None)
        queryset = Hotel.objects.all()
        if self.search_form.is_valid():
            data = self.search_form.cleaned_data
            query = data.get('q')
            if query:
                from django.db.models import Q
                queryset = queryset.filter(Q(name__icontains=query) | Q(city__icontains=query))
            start, end = data.get('check_in'), data.get('check_out')
            if start and end:
                guests = data.get('guests') or 2
                rooms_needed = data.get('rooms_count') or 1
                matching_ids = []
                for hotel in queryset.prefetch_related('room_types'):
                    for room in hotel.room_types.all():
                        if room.capacity * rooms_needed >= guests and available_room_count(room, start, end) >= rooms_needed:
                            matching_ids.append(hotel.pk)
                            break
                queryset = queryset.filter(pk__in=matching_ids)
        elif self.request.GET:
            query = self.request.GET.get('q', '').strip()
            if query:
                from django.db.models import Q
                queryset = queryset.filter(Q(name__icontains=query) | Q(city__icontains=query))
        return queryset.distinct().order_by('city', 'name')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = getattr(self, 'search_form', HotelSearchForm())
        context['destinations'] = Hotel.objects.exclude(city='').values_list('city', flat=True).distinct().order_by('city')[:6]
        context['total_properties'] = self.object_list.count()
        context['is_hotel_admin'] = self.request.user.is_authenticated and HotelAdmin.objects.filter(user=self.request.user, is_active=True).exists()
        return context


# نمایش جزئیات یک هتل
class HotelDetailView(DetailView):
    model = Hotel
    template_name = 'hotels/hotel_detail.html'
    context_object_name = 'hotel'

    def get_queryset(self):
        return Hotel.objects.prefetch_related('room_types', 'gallery_images', 'reviews').all()

    def get_context_data(self, **kwargs):
        from django.db.models import Avg, Count
        context = super().get_context_data(**kwargs)
        context['rooms'] = self.object.room_types.all().order_by('price_per_night')
        context['gallery'] = self.object.gallery_images.all()
        stats = self.object.reviews.aggregate(average=Avg('rating'), count=Count('id'))
        context['rating_average'] = stats['average']
        context['rating_count'] = stats['count']
        context['reviews'] = self.object.reviews.select_related('user')[:4]
        context['is_manager'] = self.request.user.is_authenticated and HotelAdmin.objects.filter(user=self.request.user, hotel=self.object, is_active=True).exists()
        return context


# ثبت درخواست ایجاد هتل
class HotelRequestCreateView(LoginRequiredMixin, CreateView):

    model = HotelRegistrationRequest
    form_class = HotelRegistrationRequestForm

    template_name = 'hotels/hotel_request.html'

    success_url = reverse_lazy('hotels:my_hotel_requests')

    def form_valid(self, form):

        form.instance.submitted_by = self.request.user

        return super().form_valid(form)


# مشاهده درخواست های ثبت هتل توسط کاربر
class MyHotelRequestsView(LoginRequiredMixin, ListView):

    model = HotelRegistrationRequest

    template_name = 'hotels/my_hotel_requests.html'

    context_object_name = 'requests'

    def get_queryset(self):

        return HotelRegistrationRequest.objects.filter(
            submitted_by=self.request.user
        ).order_by('-created_at')


# بررسی دسترسی مدیر کل
class SuperuserRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):

    def test_func(self):

        return self.request.user.is_superuser


# مشاهده تمام درخواست های ثبت هتل
class AdminHotelRequestsView(SuperuserRequiredMixin, ListView):

    model = HotelRegistrationRequest

    template_name = 'hotels/admin_hotel_requests.html'

    context_object_name = 'requests'

    ordering = ['-created_at']


# بررسی و تأیید یا رد درخواست ثبت هتل
class HotelRequestReviewView(SuperuserRequiredMixin, UpdateView):

    model = HotelRegistrationRequest

    form_class = HotelRegistrationReviewForm

    template_name = 'hotels/review_hotel_request.html'

    success_url = reverse_lazy('hotels:admin_hotel_requests')

    def get_queryset(self):

        return HotelRegistrationRequest.objects.filter(
            status=HotelRegistrationRequest.Status.PENDING
        )

    def form_valid(self, form):

        request_obj = form.save(commit=False)

        request_obj.reviewed_by = self.request.user

        request_obj.reviewed_at = timezone.now()

        request_obj.save()

        # در صورت تأیید درخواست، هتل ساخته می شود
        if request_obj.status == HotelRegistrationRequest.Status.APPROVED:

            hotel = Hotel.objects.create(
                name=request_obj.name,
                city=request_obj.city,
                address=request_obj.address,
                description=request_obj.description
            )

            # ثبت درخواست دهنده به عنوان مدیر هتل
            HotelAdmin.objects.get_or_create(
                user=request_obj.submitted_by,
                hotel=hotel,
                defaults={
                    'is_active': True
                }
            )

        return redirect(self.success_url)


# مشاهده هتل های تحت مدیریت کاربر
class MyHotelsView(LoginRequiredMixin, ListView):

    model = Hotel

    template_name = 'hotels/my_hotels.html'

    context_object_name = 'hotels'

    def get_queryset(self):

        return Hotel.objects.filter(
            administrators__user=self.request.user,
            administrators__is_active=True
        ).distinct()


class HotelManagerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def get_hotel(self):
        if not hasattr(self, '_hotel'):
            self._hotel = get_object_or_404(Hotel, pk=self.kwargs['hotel_pk'])
        return self._hotel

    def test_func(self):
        return HotelAdmin.objects.filter(user=self.request.user, hotel_id=self.kwargs.get('hotel_pk'), is_active=True).exists()


class HotelProfileUpdateView(HotelManagerRequiredMixin, UpdateView):
    model = Hotel
    form_class = HotelProfileForm
    template_name = 'hotels/hotel_edit.html'
    pk_url_kwarg = 'hotel_pk'

    def get_queryset(self):
        return Hotel.objects.filter(administrators__user=self.request.user, administrators__is_active=True)

    def get_success_url(self):
        return reverse('hotels:hotel_detail', kwargs={'pk': self.object.pk})


class HotelImageCreateView(HotelManagerRequiredMixin, CreateView):
    model = HotelImage
    form_class = HotelImageForm
    template_name = 'hotels/hotel_image_form.html'

    def form_valid(self, form):
        form.instance.hotel = self.get_hotel()
        messages.success(self.request, 'Gallery image uploaded successfully.')
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('hotels:hotel_detail', kwargs={'pk': self.get_hotel().pk})


class HotelImageDeleteView(LoginRequiredMixin, DeleteView):
    model = HotelImage
    template_name = 'hotels/hotel_image_confirm_delete.html'

    def get_queryset(self):
        return HotelImage.objects.filter(hotel__administrators__user=self.request.user, hotel__administrators__is_active=True)

    def get_success_url(self):
        return reverse('hotels:hotel_detail', kwargs={'pk': self.object.hotel_id})
