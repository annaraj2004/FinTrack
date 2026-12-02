# Generated migration for FinTrack upgrade

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('Tracker', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        # 1. Add receipt field to existing Expense model
        migrations.AddField(
            model_name='expense',
            name='receipt',
            field=models.FileField(blank=True, null=True, upload_to='receipts/'),
        ),

        # 2. Create Budget model
        migrations.CreateModel(
            name='Budget',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('category', models.CharField(
                    choices=[
                        ('food', 'Food & Dining'),
                        ('transport', 'Transport'),
                        ('shopping', 'Shopping'),
                        ('entertainment', 'Entertainment'),
                        ('health', 'Health & Medical'),
                        ('education', 'Education'),
                        ('utilities', 'Utilities & Bills'),
                        ('rent', 'Rent & Housing'),
                        ('travel', 'Travel'),
                        ('other_expense', 'Other Expense'),
                    ],
                    max_length=50,
                )),
                ('amount', models.DecimalField(decimal_places=2, max_digits=10)),
                ('month', models.IntegerField()),
                ('year', models.IntegerField()),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='budgets',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
            options={
                'ordering': ['category'],
                'unique_together': {('user', 'category', 'month', 'year')},
            },
        ),

        # 3. Create RecurringTransaction model
        migrations.CreateModel(
            name='RecurringTransaction',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200)),
                ('amount', models.DecimalField(decimal_places=2, max_digits=10)),
                ('transaction_type', models.CharField(
                    choices=[('income', 'Income'), ('expense', 'Expense')],
                    max_length=10,
                )),
                ('category', models.CharField(
                    choices=[
                        ('salary', 'Salary'),
                        ('freelance', 'Freelance'),
                        ('business', 'Business'),
                        ('investment', 'Investment'),
                        ('gift', 'Gift'),
                        ('other_income', 'Other Income'),
                        ('food', 'Food & Dining'),
                        ('transport', 'Transport'),
                        ('shopping', 'Shopping'),
                        ('entertainment', 'Entertainment'),
                        ('health', 'Health & Medical'),
                        ('education', 'Education'),
                        ('utilities', 'Utilities & Bills'),
                        ('rent', 'Rent & Housing'),
                        ('travel', 'Travel'),
                        ('other_expense', 'Other Expense'),
                    ],
                    max_length=50,
                )),
                ('description', models.TextField(blank=True, null=True)),
                ('frequency', models.CharField(
                    choices=[
                        ('daily', 'Daily'),
                        ('weekly', 'Weekly'),
                        ('monthly', 'Monthly'),
                        ('yearly', 'Yearly'),
                    ],
                    default='monthly',
                    max_length=10,
                )),
                ('start_date', models.DateField()),
                ('next_due_date', models.DateField()),
                ('end_date', models.DateField(blank=True, null=True)),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='recurring_transactions',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
            options={
                'ordering': ['next_due_date'],
            },
        ),

        # 4. Create FinancialGoal model
        migrations.CreateModel(
            name='FinancialGoal',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=200)),
                ('target_amount', models.DecimalField(decimal_places=2, max_digits=12)),
                ('target_date', models.DateField(blank=True, null=True)),
                ('status', models.CharField(
                    choices=[
                        ('active', 'Active'),
                        ('completed', 'Completed'),
                        ('paused', 'Paused'),
                    ],
                    default='active',
                    max_length=10,
                )),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('user', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='financial_goals',
                    to=settings.AUTH_USER_MODEL,
                )),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),

        # 5. Create GoalContribution model
        migrations.CreateModel(
            name='GoalContribution',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('amount', models.DecimalField(decimal_places=2, max_digits=10)),
                ('contribution_date', models.DateField()),
                ('note', models.TextField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('goal', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='contributions',
                    to='Tracker.financialgoal',
                )),
            ],
            options={
                'ordering': ['-contribution_date'],
            },
        ),
    ]
