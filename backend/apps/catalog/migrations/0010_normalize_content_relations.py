from django.db import migrations, models


def normalize_prequel_relations(apps, schema_editor):
    ContentRelation = apps.get_model('catalog', 'ContentRelation')
    for relation in ContentRelation.objects.filter(relation_type='prequel').iterator():
        from_content_id = relation.from_content_id
        relation.from_content_id = relation.to_content_id
        relation.to_content_id = from_content_id
        relation.relation_type = 'sequel'

        duplicate = ContentRelation.objects.filter(
            from_content_id=relation.from_content_id,
            to_content_id=relation.to_content_id,
            relation_type='sequel',
        ).exclude(pk=relation.pk).first()
        if duplicate:
            relation.delete()
        else:
            relation.save(update_fields=['from_content', 'to_content', 'relation_type'])


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0009_tag_contenttag_contentitem_tags_and_more'),
    ]

    operations = [
        migrations.RunPython(normalize_prequel_relations, migrations.RunPython.noop),
        migrations.RemoveField(
            model_name='contentrelation',
            name='is_bidirectional',
        ),
        migrations.AlterField(
            model_name='contentrelation',
            name='relation_type',
            field=models.CharField(
                choices=[
                    ('sequel', 'Sequel'),
                    ('same_universe', 'Same Universe'),
                    ('adaptation', 'Adaptation'),
                    ('part_of_franchise', 'Part Of Franchise'),
                ],
                max_length=32,
            ),
        ),
    ]
