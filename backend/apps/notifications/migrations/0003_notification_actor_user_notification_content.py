import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0005_country_normalization'),
        ('notifications', '0002_notification_uniq_notification_user_type_object'),
        ('users', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='notification',
            name='actor_user',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='triggered_notifications',
                to='users.user',
            ),
        ),
        migrations.AddField(
            model_name='notification',
            name='content',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='notifications',
                to='catalog.contentitem',
            ),
        ),
        migrations.AlterField(
            model_name='notification',
            name='type',
            field=models.CharField(
                choices=[
                    ('friend_request', 'Friend Request'),
                    ('friend_library_add', 'Friend Library Add'),
                ],
                max_length=32,
            ),
        ),
    ]
