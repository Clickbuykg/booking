from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('booking_app', '0001_initial')]

    operations = [
        migrations.AddField(
            model_name='hotel',
            name='hotel_status',
            field=models.CharField(
                choices=[('Активен', 'Активен'), ('Закрыт', 'Закрыт'), ('На ремонте', 'На ремонте')],
                default='Активен',
                max_length=32,
            ),
        ),
        migrations.AddField(
            model_name='booking',
            name='status',
            field=models.CharField(
                choices=[('Подтверждено', 'Подтверждено'), ('Отменено', 'Отменено')],
                default='Подтверждено',
                max_length=32,
            ),
        ),
    ]
