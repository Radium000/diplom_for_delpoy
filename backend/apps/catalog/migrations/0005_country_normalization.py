import django.db.models.deletion
from django.db import migrations, models


def migrate_countries_forward(apps, schema_editor):
    Country = apps.get_model('catalog', 'Country')
    ContentItem = apps.get_model('catalog', 'ContentItem')

    cache = {}
    for content in ContentItem.objects.exclude(country__isnull=True):
        raw_value = (content.country or '').strip()
        if not raw_value:
            continue
        key = raw_value.lower()
        country = cache.get(key)
        if country is None:
            country, _ = Country.objects.get_or_create(name=raw_value)
            cache[key] = country
        content.country_fk_id = country.id
        content.save(update_fields=['country_fk'])


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0004_contentitem_cover'),
    ]

    operations = [
        migrations.CreateModel(
            name='Country',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=128, unique=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
        ),
        migrations.AddField(
            model_name='contentitem',
            name='country_fk',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                to='catalog.country',
            ),
        ),
        migrations.RunPython(migrate_countries_forward, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name='contentitem',
            name='country',
        ),
        migrations.RenameField(
            model_name='contentitem',
            old_name='country_fk',
            new_name='country',
        ),
    ]
