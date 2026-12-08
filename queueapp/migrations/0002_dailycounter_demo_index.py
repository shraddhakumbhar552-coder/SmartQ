from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("queueapp", "0001_initial")]

    operations = [
        migrations.CreateModel(
            name="DailyTokenCounter",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("date", models.DateField(unique=True)),
                ("last_number", models.PositiveIntegerField(default=0)),
            ],
        ),
        migrations.AddField(
            model_name="queuetoken",
            name="is_demo",
            field=models.BooleanField(db_index=True, default=False),
        ),
        migrations.AddIndex(
            model_name="queuetoken",
            index=models.Index(fields=["status", "priority", "created_at"], name="queueapp_que_status_6bb12d_idx"),
        ),
    ]
