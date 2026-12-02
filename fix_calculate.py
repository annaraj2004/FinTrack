#!/usr/bin/env python
"""Fix the calculate_budget_status NameError in views.py"""

with open('d:\\Expence\\Tracker\\views.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the calculate_budget_status call with services. prefix
old = "status = calculate_budget_status(budget, spent)"
new = "status = services.calculate_budget_status(budget, spent)"

if old in content:
    content = content.replace(old, new)
    with open('d:\\Expence\\Tracker\\views.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print('SUCCESS: Added services. prefix to calculate_budget_status')
    print('Changed: status = calculate_budget_status(budget, spent)')
    print('To:      status = services.calculate_budget_status(budget, spent)')
else:
    print('NOTE: Could not find exact text match')
    if 'calculate_budget_status' in content:
        print('calculate_budget_status found in views.py')
    else:
        print('calculate_budget_status not found')