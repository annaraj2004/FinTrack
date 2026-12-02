#!/usr/bin/env python
"""Fix the get_budget_spending NameError in views.py"""

with open('d:\\Expence\\Tracker\\views.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the bare get_budget_spending with services.get_budget_spending
# This fixes the NameError at line 757
old = "spending = get_budget_spending(request.user, selected_month, selected_year)"
new = "spending = services.get_budget_spending(request.user, selected_month, selected_year)"

if old in content:
    content = content.replace(old, new)
    with open('d:\\Expence\\Tracker\\views.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print('SUCCESS: Fixed get_budget_spending reference')
    print('Changed: spending = get_budget_spending(...)')
    print('To:      spending = services.get_budget_spending(...)')
else:
    print('NOTE: Could not find exact text match')
    # Try alternative
    if 'spending = get_budget_spending' in content:
        print('Found bare get_budget_spending, checking context...')
    else:
        print('Bare get_budget_spending not found')