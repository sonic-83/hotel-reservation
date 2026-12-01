from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('hotels', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='hotel',
            name='image_url',
            field=models.URLField(
                blank=True,
                help_text='Optional HTTPS image URL used on the public hotel pages.',
                verbose_name='آدرس تصویر هتل',
            ),
        ),
    ]
