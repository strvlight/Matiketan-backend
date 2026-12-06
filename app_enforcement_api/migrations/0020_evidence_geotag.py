from django.db import migrations, models

# App label = the app folder that contains this "migrations" package
APP_LABEL = __package__.split('.')[-2]


class Migration(migrations.Migration):

    dependencies = [
        (APP_LABEL, '0019_adminprofile'),
    ]

    operations = [
        migrations.AddField(
            model_name='evidence',
            name='latitude',
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='evidence',
            name='longitude',
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='evidence',
            name='accuracy',
            field=models.FloatField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='evidence',
            name='address',
            field=models.CharField(blank=True, default='', max_length=255),
        ),
        migrations.AddField(
            model_name='evidence',
            name='captured_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
