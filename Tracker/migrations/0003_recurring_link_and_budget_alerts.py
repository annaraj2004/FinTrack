# Adds a nullable link from generated expenses back to their schedule,
# and stores budget threshold alerts. Existing Expense rows are unchanged.

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('Tracker', '0002_budget_financialgoal_goalcontribution_recurringtransaction'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='expense',
            name='recurring_source',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='generated_expenses',
                to='Tracker.recurringtransaction',
            ),
        ),
        migrations.AddConstraint(
            model_name='expense',
            constraint=models.UniqueConstraint(
                fields=('recurring_source', 'date'),
                name='uniq_recurring_expense_per_date',
            ),
        ),
        migrations.AddIndex(
            model_name='budget',
            index=models.Index(fields=['user', 'year', 'month'], name='Tracker_bud_user_id_ym_idx'),
        ),
        migrations.CreateModel(
            name='BudgetAlert',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('category', models.CharField(max_length=50)),
                ('month', models.IntegerField()),
                ('year', models.IntegerField()),
                ('level', models.CharField(
                    choices=[
                        ('warning', '80% of budget'),
                        ('reached', '100% of budget'),
                        ('exceeded', 'Budget exceeded'),
                    ],
                    max_length=10,
                )),
                ('message', models.CharField(max_length=255)),
                ('is_dismissed', models.BooleanField(default=False)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('budget', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='alerts',
                    to='Tracker.budget',
                )),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='budget_alerts',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
            options={
                'ordering': ['-created_at'],
                'unique_together': {('user', 'category', 'month', 'year', 'level')},
            },
        ),
        migrations.AddIndex(
            model_name='budgetalert',
            index=models.Index(fields=['user', 'is_dismissed'], name='Tracker_bud_user_id_dism_idx'),
        ),
    ]
