from django.db import migrations, models
import django.utils.timezone


def populate_token_dates(apps, schema_editor):
    QueueToken = apps.get_model("queueapp", "QueueToken")
    alias = schema_editor.connection.alias
    for token in QueueToken.objects.using(alias).all().only("id", "created_at").iterator():
        created = token.created_at
        if django.utils.timezone.is_aware(created):
            token_date = django.utils.timezone.localtime(created).date()
        else:
            token_date = created.date()
        QueueToken.objects.using(alias).filter(pk=token.pk).update(token_date=token_date)


class Migration(migrations.Migration):
    dependencies = [("queueapp", "0002_dailycounter_demo_index")]
    operations = [
        migrations.AddField(
            model_name="queuetoken",
            name="token_date",
            field=models.DateField(null=True, db_index=True),
        ),
        migrations.RunPython(populate_token_dates, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="queuetoken",
            name="token_date",
            field=models.DateField(default=django.utils.timezone.localdate, db_index=True),
        ),
        migrations.RemoveConstraint(
            model_name="queuetoken",
            name="unique_daily_token_timestamp",
        ),
        migrations.AddConstraint(
            model_name="queuetoken",
            constraint=models.UniqueConstraint(fields=("token_date", "token_number"), name="unique_token_per_campus_day"),
        ),
    ]
