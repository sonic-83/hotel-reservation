from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [('hotels', '0002_hotel_image_url')]
    operations = [
        migrations.AddField(
            model_name='hotel',
            name='cover_image',
            field=models.ImageField(blank=True, null=True, upload_to='hotels/covers/', verbose_name='Cover image'),
        ),
        migrations.CreateModel(
            name='HotelImage',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('image', models.ImageField(upload_to='hotels/gallery/')),
                ('caption', models.CharField(blank=True, max_length=160)),
                ('sort_order', models.PositiveSmallIntegerField(default=0)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('hotel', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='gallery_images', to='hotels.hotel')),
            ],
            options={'ordering': ['sort_order', '-created_at'], 'verbose_name': 'Hotel gallery image', 'verbose_name_plural': 'Hotel gallery images'},
        ),
    ]
