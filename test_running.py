#!/usr/bin/env python
import django
import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'ExpenseTracker.settings'
django.setup()

from Tracker.models import Expense, Budget, RecurringTransaction, FinancialGoal, GoalContribution, BudgetAlert
from django.contrib.auth.models import User
from django.db import models as django_models

print('Testing models...')
print('All models imported successfully')

user = User.objects.first()
if user:
    print(f'\nUser: {user.username}')
    
    summary = Expense.objects.filter(user=user).aggregate(
        total_income=django_models.Sum('amount', filter=django_models.Q(transaction_type='income')),
        total_expenses=django_models.Sum('amount', filter=django_models.Q(transaction_type='expense')),
    )
    print(f'Summary: income={summary["total_income"]}, expenses={summary["total_expenses"]}')
    
    budgets = Budget.objects.filter(user=user)
    print(f'Budgets count: {budgets.count()}')
    for b in budgets:
        print(f'  Budget: {b.category} - ₹{b.amount} - {b.month}/{b.year}')
    
    recurring = RecurringTransaction.objects.filter(user=user)
    print(f'Recurring count: {recurring.count()}')
    for r in recurring:
        print(f'  Recurring: {r.title} - ₹{r.amount} - {r.frequency}')
    
    goals = FinancialGoal.objects.filter(user=user)
    print(f'Goals count: {goals.count()}')
    for g in goals:
        print(f'  Goal: target={g.target_amount}, status={g.status}')
    
    if goals:
        contributions = GoalContribution.objects.filter(goal=goals.first())
        print(f'Contributions count: {contributions.count()}')
    
    alerts = BudgetAlert.objects.filter(user=user)
    print(f'Alerts count: {alerts.count()}')
    for a in alerts:
        print(f'  Alert: {a.category} {a.level} - dismissed: {a.is_dismissed}')
else:
    print('\nNo users found in database')