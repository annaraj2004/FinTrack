import re

with open('d:\\Expence\\Tracker\\views.py', 'r') as f:
    content = f.read()

# Replace the budget_list_view function
old_func = """@login_required
def budget_list_view(request):
    \"\"\"\n    List the logged-in user's budgets for a selected month/year.\n    Shows spending progress per category using services.get_budget_spending().\n    GET only.\n    \"\"\"\n    today = date.today()\n\n    try:\n        selected_month = int(request.GET.get('month', today.month))\n        if not (1 <= selected_month <= 12):\n            selected_month = today.month\n    except ValueError:\n        selected_month = today.month\n\n    try:\n        selected_year = int(request.GET.get('year', today.year))\n    except ValueError:\n        selected_year = today.year\n\n    budgets = Budget.objects.filter(\n        user=request.user,\n        month=selected_month,\n        year=selected_year,\n    )\n\n    spending = services.get_budget_spending(request.user, selected_month, selected_year)\n\n    budget_data = []\n    for budget in budgets:\n        spent = spending.get(budget.category, Decimal('0.00'))\n        status = services.calculate_budget_status(budget, spent)\n        budget_data.append({\n            'budget': budget,\n            **status,\n        })\n\n    month_options = [(i, calendar.month_name[i]) for i in range(1, 13)]\n    year_options = list(range(today.year - 2, today.year + 2))\n\n    context = {\n        'budget_data': budget_data,\n        'selected_month': selected_month,\n        'selected_year': selected_year,\n        'month_options': month_options,\n        'year_options': year_options,\n        'month_name': calendar.month_name[selected_month],\n        'page_title': 'Budgets',\n    }\n\n    return render(request, 'budgets/budget_list.html', context)"""

new_func = """@login_required
def budget_list_view(request):
    \"\"\"\n    List the logged-in user's budgets for a selected month/year.\n    Shows spending progress per category using services.get_budget_spending().\n    GET only.\n    \"\"\"\n    today = date.today()\n\n    try:\n        selected_month = int(request.GET.get('month', today.month))\n        if not (1 <= selected_month <= 12):\n            selected_month = today.month\n    except ValueError:\n        selected_month = today.month\n\n    try:\n        selected_year = int(request.GET.get('year', today.year))\n    except ValueError:\n        selected_year = today.year\n\n    budgets = Budget.objects.filter(\n        user=request.user,\n        month=selected_month,\n        year=selected_year,\n    )\n\n    spending = get_budget_spending(request.user, selected_month, selected_year)\n\n    budget_data = []\n    for budget in budgets:\n        spent = spending.get(budget.category, Decimal('0.00'))\n        status = calculate_budget_status(budget, spent)\n        budget_data.append({\n            'budget': budget,\n            **status,\n        })\n\n    # Sync budget alerts for this month/year\n    sync_budget_alerts(request.user, selected_month, selected_year)\n\n    month_options = [(i, calendar.month_name[i]) for i in range(1, 13)]\n    year_options = list(range(today.year - 2, today.year + 2))\n\n    context = {\n        'budget_data': budget_data,\n        'selected_month': selected_month,\n        'selected_year': selected_year,\n        'month_options': month_options,\n        'year_options': year_options,\n        'month_name': calendar.month_name[selected_month],\n        'page_title': 'Budgets',\n        'active_alerts': active_budget_alerts(request.user, selected_month, selected_year),\n    }\n\n    return render(request, 'budgets/budget_list.html', context)"""

if old_func in content:
    content = content.replace(old_func, new_func)
    with open('d:\\Expence\\Tracker\\views.py', 'w') as f:
        f.write(content)
    print('Updated budget_list_view')
else:
    print('Could not find the target function to replace')