#!/usr/bin/env python
import django
import os
os.environ['DJANGO_SETTINGS_MODULE'] = 'ExpenseTracker.settings'
django.setup()

from Tracker.models import RecurringTransaction, Expense
from django.contrib.auth.models import User
from decimal import Decimal

user = User.objects.first()
print(f'User: {user.username}')

# Create a test recurring transaction
rt = RecurringTransaction.objects.create(
    user=user,
    title='Test Recurring Expense',
    amount=Decimal('100.00'),
    transaction_type='expense',
    category='food',
    frequency='monthly',
    start_date=os.sys.date.today() if hasattr(os, 'sys') else __import__('datetime').date.today(),
    next_due_date=os.sys.date.today() if hasattr(os, 'sys') else __import__('datetime').date.today(),
    is_active=True
)
print(f'Created recurring transaction: {rt.title}')

# Run the management command
import subprocess
result = subprocess.run(
    ['python', 'manage.py', 'generate_recurring_transactions'],
    cwd='d:\\Expence',
    capture_output=True,
    text=True
)
print('STDOUT:', result.stdout)
print('STDERR:', result.stderr)
print('Return code:', result.returncode)

# Check expenses count
expenses = Expense.objects.filter(user=user)
print(f'Expenses count: {expenses.count()}')
for e in expenses[:3]:
    print(f'  - {e.title} on {e.date}: ₹{e.amount}')