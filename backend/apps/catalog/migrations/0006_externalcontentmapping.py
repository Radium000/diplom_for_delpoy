from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0005_country_normalization'),
    ]

    operations = [
        migrations.CreateModel(
            name='ExternalContentMapping',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                (
                    'source',
                    models.CharField(
                        choices=[
                            ('tmdb', 'TMDb'),
                            ('rawg', 'RAWG'),
                            ('google_books', 'Google Books'),
                            ('open_library', 'Open Library'),
                        ],
                        max_length=32,
                    ),
                ),
                ('external_id', models.CharField(max_length=255)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                (
                    'content_item',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='external_mappings',
                        to='catalog.contentitem',
                    ),
                ),
            ],
        ),
        migrations.AddConstraint(
            model_name='externalcontentmapping',
            constraint=models.UniqueConstraint(
                fields=('source', 'external_id'),
                name='uniq_external_content_source_id',
            ),
        ),
    ]
