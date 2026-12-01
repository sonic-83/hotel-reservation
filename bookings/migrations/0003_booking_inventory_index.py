from django.db import migrations, models
from django.db.models import F, Q


class Migration(migrations.Migration):
    dependencies = [('bookings', '0002_initial')]
    operations = [
        migrations.AddConstraint(
            model_name='booking',
            constraint=models.CheckConstraint(condition=Q(check_out__gt=F('check_in')), name='booking_checkout_after_checkin'),
        ),
        migrations.AddIndex(
            model_name='booking',
            index=models.Index(fields=['room_type', 'check_in', 'check_out', 'status'], name='booking_room_dates_idx'),
        ),
    ]
