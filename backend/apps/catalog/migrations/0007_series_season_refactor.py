import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('catalog', '0006_externalcontentmapping'),
    ]

    operations = [
        migrations.AlterField(
            model_name='contentitem',
            name='type',
            field=models.CharField(
                choices=[('game', 'Game'), ('movie', 'Movie'), ('book', 'Book'), ('season', 'Season')],
                max_length=16,
            ),
        ),
        migrations.DeleteModel(
            name='Series',
        ),
        migrations.CreateModel(
            name='Series',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=255)),
                ('original_title', models.CharField(blank=True, max_length=255, null=True)),
                ('description', models.TextField(blank=True, null=True)),
                ('cover', models.FileField(blank=True, null=True, upload_to='series_covers/')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                (
                    'country',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        to='catalog.country',
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name='Season',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('season_number', models.IntegerField()),
                ('episodes_count', models.IntegerField()),
                ('episode_duration_avg', models.IntegerField()),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                (
                    'content',
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='season',
                        to='catalog.contentitem',
                    ),
                ),
                (
                    'series',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='seasons',
                        to='catalog.series',
                    ),
                ),
            ],
            options={
                'constraints': [
                    models.UniqueConstraint(fields=('series', 'season_number'), name='uniq_series_season_number'),
                ],
            },
        ),
    ]
