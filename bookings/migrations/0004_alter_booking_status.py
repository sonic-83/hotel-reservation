from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('bookings', '0003_booking_inventory_index')]
    operations = [
        migrations.AlterField(
            model_name='booking',
            name='status',
            field=models.CharField(choices=[('pending', 'Pending confirmation'), ('confirmed', 'Confirmed'), ('cancelled', 'Cancelled'), ('completed', 'Completed')], default='pending', max_length=10, verbose_name='وضعیت رزرو'),
        ),
    ]
