#!/usr/bin/env python
"""Fix the active_budget_alerts NameError in views.py"""

with open('d:\\Expence\\Tracker\\views.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the active_budget_alerts call with services. prefix
old = "active_budget_alerts(request.user, selected_month, selected_year)"
new = "services.active_budget_alerts(request.user, selected_month, selected_year)"

if old in content:
    content = content.replace(old, new)
    with open('d:\\Expence\\Tracker\\views.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print('SUCCESS: Added services. prefix to active_budget_alerts')
    print('Changed: active_budget_alerts(request.user, selected_month, selected_year)')
    print('To:      services.active_budget_alerts(request.user, selected_month, selected_year)')
else:
    print('NOTE: Could not find exact text match')
    if 'active_budget_alerts' in content:
        print('active_budget_alerts found in views.py')
    else:
        print('active_budget_alerts not found')