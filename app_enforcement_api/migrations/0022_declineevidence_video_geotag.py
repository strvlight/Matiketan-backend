from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('app_enforcement_api', '0021_ticket_clamp_id'),
    ]

    operations = [
        migrations.AddField(
            model_name='declineevidence',
            name='file_type',
            field=models.CharField(default='photo', max_length=10),
        ),
        migrations.AlterField(
            model_name='declineevidence',
            name='data',
            field=models.BinaryField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='declineevidence',
            name='video',
            field=models.FileField(blank=True, null=True, upload_to='decline_videos/'),
        ),
        migrations.AddField(
            model_name='declineevidence',
            name='latitude',
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='declineevidence',
            name='longitude',
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='declineevidence',
            name='accuracy',
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='declineevidence',
            name='address',
            field=models.CharField(blank=True, default='', max_length=255),
        ),
        migrations.AddField(
            model_name='declineevidence',
            name='captured_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
