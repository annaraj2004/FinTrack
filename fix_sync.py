#!/usr/bin/env python
"""Fix the sync_budget_alerts NameError in views.py"""

with open('d:\\Expence\\Tracker\\views.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace the sync_budget_alerts call with proper import reference
# The function sync_budget_alerts is defined in services.py and should be called
old = "sync_budget_alerts(request.user, selected_month, selected_year)"
# Check if services. prefix is needed or if it's already a local function
# Looking at the original code, sync_budget_alerts is defined in services.py
new = "sync_budget_alerts(request.user, selected_month, selected_year)"

# Since sync_budget_alerts is a standalone function in services.py module,
# we need to import it or reference it properly
# Looking at the views.py, services module is imported as 'services'
# But sync_budget_alerts is a top-level function in services.py

# Let me check if it should be services.sync_budget_alerts or just sync_budget_alerts
if 'services.sync_budget_alerts' not in content and 'sync_budget_alerts' in content:
    # Need to add services. prefix
    content = content.replace(
        'sync_budget_alerts(request.user, selected_month, selected_year)',
        'services.sync_budget_alerts(request.user, selected_month, selected_year)'
    )
    with open('d:\\Expence\\Tracker\\views.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print('SUCCESS: Added services. prefix to sync_budget_alerts')
else:
    print('Checking context...')
    if 'sync_budget_alerts' in content:
        print('sync_budget_alerts found in views.py')
    else:
        print('sync_budget_alerts not found')