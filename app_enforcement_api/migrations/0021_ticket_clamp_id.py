from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('app_enforcement_api', '0020_evidence_geotag'),
    ]

    operations = [
        migrations.AddField(
            model_name='ticket',
            name='clamp_id',
            field=models.CharField(blank=True, default='', max_length=30),
        ),
    ]
