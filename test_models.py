import django
import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'ExpenseTracker.settings'
django.setup()

from Tracker.models import Expense, Budget, RecurringTransaction, FinancialGoal, GoalContribution, BudgetAlert
from django.contrib.auth.models import User

print('All models imported successfully')
print('Budget fields:', [f.name for f in Budget._meta.fields])
print('Expense fields:', [f.name for f in Expense._meta.fields])
print('RecurringTransaction fields:', [f.name for f in RecurringTransaction._meta.fields])
print('FinancialGoal fields:', [f.name for f in FinancialGoal._meta.fields])
print('GoalContribution fields:', [f.name for f in GoalContribution._meta.fields])
print('BudgetAlert fields:', [f.name for f in BudgetAlert._meta.fields])

# Test user lookup
user = User.objects.first()
if user:
    print('\nUser:', user.username)
    print('User email:', user.email)
    
    # Test expense summary
    from django.db import models as django_models
    summary = Expense.objects.filter(user=user).aggregate(
        total_income=django_models.Sum('amount', filter=django_models.Q(transaction_type='income')),
        total_expenses=django_models.Sum('amount', filter=django_models.Q(transaction_type='expense')),
    )
    print('Summary:', summary)
    
    # Test budget queries
    budgets = Budget.objects.filter(user=user)
    print('Budgets count:', budgets.count())
    for b in budgets:
        print(f'  Budget: {b.category} - ₹{b.amount} - {b.month}/{b.year}')
    
    # Test recurring transactions
    recurring = RecurringTransaction.objects.filter(user=user)
    print('Recurring transactions count:', recurring.count())
    for r in recurring:
        print(f'  Recurring: {r.title} - ₹{r.amount} - {r.frequency}')
    
    # Test financial goals
    goals = FinancialGoal.objects.filter(user=user)
    print('Financial goals count:', goals.count())
    for g in goals:
        print(f'  Goal: {g.target_amount} - {g.status}')
    
    # Test goal contributions
    contributions = GoalContribution.objects.filter(goal=goals.first()) if goals else []
    print('Goal contributions count:', contributions.count())
    
    # Test budget alerts
    alerts = BudgetAlert.objects.filter(user=user)
    print('Budget alerts count:', alerts.count())
    for a in alerts:
        print(f'  Alert: {a.category} {a.level} - dismissed: {a.is_dismissed}')
else:
    print('\nNo users found in database')