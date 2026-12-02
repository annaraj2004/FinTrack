#!/usr/bin/env python
"""Script to update the views.py file with all required functionality."""

import re

with open('d:\\Expence\\Tracker\\views.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update budget_list_view to add sync_budget_alerts (already done partially)

# 2. Update recurring views - check if they need updating
# The recurring views should already exist based on earlier analysis

# 3. Update goal views - check if they need updating
# The goal views should already exist based on earlier analysis

# 4. Ensure CSV import/export views are correct
# Check if csv_export_view and csv_import_view exist and are correct

# 5. Check that the profile view exists
# Check if the change_password_view exists

# 6. Add any missing imports or functionality

# Let me verify the key functions exist
key_functions = [
    'budget_list_view',
    'budget_add_view', 
    'budget_edit_view',
    'budget_delete_view',
    'recurring_list_view',
    'recurring_add_view',
    'recurring_edit_view',
    'recurring_delete_view',
    'recurring_toggle_view',
    'goals_list_view',
    'goal_add_view',
    'goal_edit_view',
    'goal_delete_view',
    'goal_contribute_view',
    'csv_export_view',
    'csv_import_view',
    'profile_view',
    'change_password_view',
]

for func in key_functions:
    if f'def {func}' in content:
        print(f'✓ {func} exists')
    else:
        print(f'✗ {func} MISSING')

print('\n--- Verification complete ---')