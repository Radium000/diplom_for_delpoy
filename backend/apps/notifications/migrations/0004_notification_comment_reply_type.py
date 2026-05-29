from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('notifications', '0003_notification_actor_user_notification_content'),
    ]

    operations = [
        migrations.AlterField(
            model_name='notification',
            name='type',
            field=models.CharField(
                choices=[
                    ('friend_request', 'Friend Request'),
                    ('friend_library_add', 'Friend Library Add'),
                    ('comment_reply', 'Comment Reply'),
                ],
                max_length=32,
            ),
        ),
    ]
