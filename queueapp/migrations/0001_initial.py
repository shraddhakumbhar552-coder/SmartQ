# Generated initial migration for QueueToken.
import django.conf
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(django.conf.settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="QueueToken",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("token_number", models.PositiveIntegerField()),
                ("service", models.CharField(choices=[("Bonafide Certificate","Bonafide Certificate"),("Leaving Certificate","Leaving Certificate"),("Admission Enquiry","Admission Enquiry"),("Fee Related","Fee Related"),("Other","Other")], max_length=40)),
                ("description", models.CharField(blank=True, max_length=250)),
                ("status", models.CharField(choices=[("WAITING","Waiting"),("SERVING","Serving"),("COMPLETED","Completed"),("CANCELLED","Cancelled")], default="WAITING", max_length=12)),
                ("priority", models.CharField(choices=[("NORMAL","Normal"),("HIGH","High")], default="NORMAL", max_length=10)),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now)),
                ("called_at", models.DateTimeField(blank=True, null=True)),
                ("completed_at", models.DateTimeField(blank=True, null=True)),
                ("student", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="queue_tokens", to=django.conf.settings.AUTH_USER_MODEL)),
            ],
            options={"ordering":["created_at","token_number"]},
        ),
        migrations.AddConstraint(
            model_name="queuetoken",
            constraint=models.UniqueConstraint(fields=("token_number","created_at"), name="unique_daily_token_timestamp"),
        ),
    ]
