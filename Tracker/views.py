"""
Views for the FinTrack Expense Tracker Application
====================================================

Views are Python functions that:
1. Receive an HTTP request
2. Perform business logic (query the database, process forms)
3. Return an HTTP response (usually a rendered HTML template)

Each view corresponds to a URL pattern defined in urls.py.

View list:
- home_redirect          → redirect / to login or dashboard
- register_view          → user registration
- login_view             → user login
- logout_view            → user logout
- dashboard_view         → main dashboard with financial summary + budget insights
- transactions_view      → list all transactions with search/filter/sort
- add_transaction        → add a new transaction (with receipt upload)
- edit_transaction       → edit an existing transaction (with receipt upload)
- delete_transaction     → delete a transaction
- reports_view           → monthly financial reports + year-over-year comparison

New views:
- budget_list_view       → list budgets with spending progress
- budget_add_view        → create new budget
- budget_edit_view       → edit existing budget
- budget_delete_view     → delete a budget
- recurring_list_view    → list recurring transactions
- recurring_add_view     → create recurring transaction
- recurring_edit_view    → edit recurring transaction
- recurring_delete_view  → delete recurring transaction
- recurring_toggle_view  → toggle is_active on a recurring transaction
- goals_list_view        → list financial goals with progress
- goal_add_view          → create a financial goal
- goal_edit_view         → edit a financial goal
- goal_delete_view       → delete a financial goal
- goal_contribute_view   → add a contribution to a goal
- csv_export_view        → export transactions as CSV
- csv_import_view        → import transactions from CSV
- profile_view           → view/update user profile
- change_password_view   → change user password
- forecast_view          → JSON API for spending forecast chart
"""

import csv
import io
from decimal import Decimal, InvalidOperation
from datetime import date, datetime
import calendar

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db import connection, IntegrityError, transaction
from django.db.models import Sum, Count, Q
from django.http import HttpResponse, JsonResponse
from django.utils import timezone

from .models import Expense, Budget, RecurringTransaction, FinancialGoal, GoalContribution
from .forms import (
    UserRegistrationForm, UserLoginForm, ExpenseForm,
    BudgetForm, RecurringTransactionForm, FinancialGoalForm,
    GoalContributionForm, CSVImportForm, ProfileUpdateForm,
)
from . import services


# ==============================================================
# HELPER FUNCTIONS
# ==============================================================

def get_financial_summary(user):
    """
    Calculate the core financial figures for the logged-in user.
    
    Returns a dictionary containing:
    - total_income: Sum of all income transactions
    - total_expenses: Sum of all expense transactions
    - balance: total_income - total_expenses
    - total_transactions: Count of all transactions
    
    Uses Django ORM aggregate functions (Sum, Count).
    """
    # Get all transactions belonging to this user
    user_transactions = Expense.objects.filter(user=user)

    # Sum of all income transactions
    total_income = user_transactions.filter(
        transaction_type='income'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    # Sum of all expense transactions
    total_expenses = user_transactions.filter(
        transaction_type='expense'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    # Balance = Income - Expenses
    balance = total_income - total_expenses

    # Total count of all transactions
    total_transactions = user_transactions.count()

    return {
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': balance,
        'total_transactions': total_transactions,
    }


def get_monthly_summary(user, year, month):
    """
    Calculate income and expenses for a specific month using Django ORM.

    Example raw SQL equivalent:
      SELECT transaction_type, SUM(amount)
      FROM tracker_expense
      WHERE user_id = %s AND YEAR(date) = %s AND MONTH(date) = %s
      GROUP BY transaction_type;
    """
    monthly = Expense.objects.filter(
        user=user,
        date__year=year,
        date__month=month,
    )

    monthly_income = monthly.filter(
        transaction_type='income'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    monthly_expenses = monthly.filter(
        transaction_type='expense'
    ).aggregate(total=Sum('amount'))['total'] or Decimal('0')

    monthly_balance = monthly_income - monthly_expenses

    return {
        'monthly_income': monthly_income,
        'monthly_expenses': monthly_expenses,
        'monthly_balance': monthly_balance,
        'month_name': calendar.month_name[month],
        'year': year,
    }


def get_category_breakdown(user, year=None, month=None):
    """
    Get expense breakdown by category using Django ORM with GROUP BY.

    This demonstrates a raw SQL concept:
      SELECT category, SUM(amount) as total
      FROM tracker_expense
      WHERE user_id = %s AND transaction_type = 'expense'
      GROUP BY category
      ORDER BY total DESC;
    
    If year and month are provided, filter to that period.
    """
    queryset = Expense.objects.filter(
        user=user,
        transaction_type='expense',
    )

    if year and month:
        queryset = queryset.filter(date__year=year, date__month=month)

    # Group by category and sum amounts
    category_data = queryset.values('category').annotate(
        total=Sum('amount')
    ).order_by('-total')

    # Get the total for calculating percentages
    grand_total = sum(item['total'] for item in category_data) or Decimal('1')

    # Build a list of dicts with category name, total, and percentage
    result = []
    for item in category_data:
        # Find the human-readable category name from CATEGORY_CHOICES
        category_display = dict(Expense.CATEGORY_CHOICES).get(
            item['category'], item['category']
        )
        percentage = round((item['total'] / grand_total) * 100, 1)
        result.append({
            'category': item['category'],
            'category_display': category_display,
            'total': item['total'],
            'percentage': percentage,
        })

    return result


# ==============================================================
# AUTHENTICATION VIEWS
# ==============================================================

def home_redirect(request):
    """
    Root URL handler (/).
    Redirects authenticated users to the dashboard,
    unauthenticated users to the login page.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


def register_view(request):
    """
    Handle user registration.

    GET  → show the empty registration form
    POST → validate and save the new user
    """
    # If the user is already logged in, send them to the dashboard
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        # Populate the form with submitted data
        form = UserRegistrationForm(request.POST)

        if form.is_valid():
            # Save the new user to the database (password is hashed inside form.save())
            user = form.save()

            # Automatically log in the new user after registration
            login(request, user)

            # Add a success flash message
            messages.success(
                request,
                f'Welcome, {user.first_name or user.username}! '
                f'Your account has been created successfully.'
            )
            return redirect('dashboard')
        else:
            # Form has errors – they will be displayed in the template
            messages.error(request, 'Please correct the errors below.')

    else:
        # GET request – show an empty form
        form = UserRegistrationForm()

    return render(request, 'register.html', {'form': form})


def login_view(request):
    """
    Handle user login.

    GET  → show the login form
    POST → validate credentials and log in
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)

        if form.is_valid():
            # form.get_user() returns the authenticated User object
            user = form.get_user()
            login(request, user)

            messages.success(
                request,
                f'Welcome back, {user.first_name or user.username}!'
            )

            # Redirect to 'next' parameter if present (e.g., from @login_required)
            next_url = request.GET.get('next', 'dashboard')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password. Please try again.')

    else:
        form = UserLoginForm(request)

    return render(request, 'login.html', {'form': form})


def logout_view(request):
    """
    Handle user logout.
    Only accepts POST requests for security (prevents CSRF logout attacks).
    """
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


# ==============================================================
# DASHBOARD VIEW
# ==============================================================

@login_required
def dashboard_view(request):
    """
    Main dashboard page.

    Displays:
    - Financial summary cards (income, expenses, balance, count)
    - Current month's overview
    - 5 most recent transactions
    - Category-wise expense breakdown for current month
    - Budget progress for current month
    - Financial insights from services module
    
    @login_required decorator ensures only authenticated users can access this.
    Unauthenticated users are redirected to LOGIN_URL defined in settings.py.
    """
    today = date.today()

    # Overall financial summary
    summary = get_financial_summary(request.user)

    # This month's summary
    monthly = get_monthly_summary(request.user, today.year, today.month)

    # 5 most recent transactions for the "Recent Transactions" section
    recent_transactions = Expense.objects.filter(
        user=request.user
    ).order_by('-created_at')[:5]

    # Category breakdown for current month expenses
    category_data = get_category_breakdown(request.user, today.year, today.month)

    # --- Budget data for current month ---
    budgets = Budget.objects.filter(user=request.user, month=today.month, year=today.year)
    spending = services.get_budget_spending(request.user, today.month, today.year)
    budget_data = []
    for budget in budgets:
        spent = spending.get(budget.category, Decimal('0.00'))
        status = services.calculate_budget_status(budget, spent)
        budget_data.append({
            'budget': budget,
            **status,
        })

    # --- Financial insights ---
    insights = services.generate_financial_insights(request.user, today.month, today.year)

    # --- Raw SQL Demo ---
    # Monthly trend (last 6 months) using raw SQL
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                YEAR(date) as yr,
                MONTH(date) as mn,
                MONTHNAME(date) as month_name,
                SUM(CASE WHEN transaction_type = 'income' THEN amount ELSE 0 END) as income,
                SUM(CASE WHEN transaction_type = 'expense' THEN amount ELSE 0 END) as expenses
            FROM tracker_expense
            WHERE user_id = %s
              AND date >= DATE_SUB(CURDATE(), INTERVAL 6 MONTH)
            GROUP BY YEAR(date), MONTH(date), MONTHNAME(date)
            ORDER BY yr ASC, mn ASC
        """, [request.user.id])

        # fetchall() returns a list of tuples; convert to list of dicts
        columns = [col[0] for col in cursor.description]
        monthly_trend = [dict(zip(columns, row)) for row in cursor.fetchall()]

    context = {
        **summary,                          # Unpack summary dict into context
        **monthly,                          # Unpack monthly dict into context
        'recent_transactions': recent_transactions,
        'category_data': category_data,
        'monthly_trend': monthly_trend,
        'budget_data': budget_data,
        'insights': insights,
        'today': today,
        'page_title': 'Dashboard',
    }

    return render(request, 'dashboard.html', context)


# ==============================================================
# TRANSACTION VIEWS (CRUD)
# ==============================================================

@login_required
def transactions_view(request):
    """
    Display all transactions with search, filter, and sort capabilities.

    Supports:
    - Search: by title, category display, description
    - Filter by type: income / expense
    - Filter by category
    - Filter by date range
    - Filter by amount range (amount_min / amount_max)
    - Sort by: date_desc, date_asc, amount_desc, amount_asc
    - Pagination (10 items per page)
    """
    # Start with all transactions belonging to the logged-in user
    # Security: .filter(user=request.user) ensures isolation between users
    transactions = Expense.objects.filter(user=request.user)

    # --- SEARCH ---
    search_query = request.GET.get('search', '').strip()
    if search_query:
        transactions = transactions.filter(
            Q(title__icontains=search_query) |
            Q(category__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # --- FILTER BY TYPE ---
    filter_type = request.GET.get('type', '').strip()
    if filter_type in ['income', 'expense']:
        transactions = transactions.filter(transaction_type=filter_type)

    # --- FILTER BY CATEGORY ---
    filter_category = request.GET.get('category', '').strip()
    if filter_category:
        transactions = transactions.filter(category=filter_category)

    # --- FILTER BY DATE RANGE ---
    date_from = request.GET.get('date_from', '').strip()
    date_to = request.GET.get('date_to', '').strip()

    if date_from:
        try:
            transactions = transactions.filter(date__gte=date_from)
        except ValueError:
            pass  # Ignore invalid date format

    if date_to:
        try:
            transactions = transactions.filter(date__lte=date_to)
        except ValueError:
            pass

    # --- FILTER BY AMOUNT RANGE ---
    amount_min = request.GET.get('amount_min', '').strip()
    amount_max = request.GET.get('amount_max', '').strip()

    if amount_min:
        try:
            transactions = transactions.filter(amount__gte=Decimal(amount_min))
        except (InvalidOperation, ValueError):
            pass

    if amount_max:
        try:
            transactions = transactions.filter(amount__lte=Decimal(amount_max))
        except (InvalidOperation, ValueError):
            pass

    # --- SORT ---
    sort_by = request.GET.get('sort_by', 'date_desc').strip()
    sort_map = {
        'date_desc': ('-date', '-created_at'),
        'date_asc': ('date', 'created_at'),
        'amount_desc': ('-amount', '-date'),
        'amount_asc': ('amount', '-date'),
    }
    ordering = sort_map.get(sort_by, ('-date', '-created_at'))
    transactions = transactions.order_by(*ordering)

    # --- PAGINATION ---
    paginator = Paginator(transactions, 10)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    # Pass all category choices to populate the category filter dropdown
    category_choices = Expense.CATEGORY_CHOICES

    context = {
        'page_obj': page_obj,
        'transactions': page_obj,  # Template uses 'transactions' name
        'search_query': search_query,
        'filter_type': filter_type,
        'filter_category': filter_category,
        'date_from': date_from,
        'date_to': date_to,
        'amount_min': amount_min,
        'amount_max': amount_max,
        'sort_by': sort_by,
        'category_choices': category_choices,
        'total_count': transactions.count(),
        'page_title': 'Transactions',
    }

    return render(request, 'transactions.html', context)


@login_required
def add_transaction(request):
    """
    Add a new income or expense transaction.

    GET  → show empty ExpenseForm
    POST → validate, save to database (with optional receipt upload), redirect
    """
    if request.method == 'POST':
        # Pass request.FILES to handle file uploads
        form = ExpenseForm(request.POST, request.FILES)

        if form.is_valid():
            # Don't save to DB yet – we need to set the user first
            expense = form.save(commit=False)
            # Associate this transaction with the currently logged-in user
            expense.user = request.user
            expense.save()

            messages.success(
                request,
                f'Transaction "{expense.title}" added successfully!'
            )
            return redirect('transactions')
        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        # Pre-fill the date with today's date for convenience
        form = ExpenseForm(initial={'date': date.today()})

    context = {
        'form': form,
        'page_title': 'Add Transaction',
    }

    return render(request, 'add_transaction.html', context)


@login_required
def edit_transaction(request, transaction_id):
    """
    Edit an existing transaction.

    Security: get_object_or_404 with user=request.user ensures that
    users can ONLY edit their own transactions. If a user tries to edit
    someone else's transaction, they get a 404 error.

    GET  → show form pre-filled with existing data
    POST → validate and save updated data (with optional receipt upload)
    """
    # Fetch the transaction – 404 if not found OR if it belongs to another user
    expense = get_object_or_404(Expense, id=transaction_id, user=request.user)

    if request.method == 'POST':
        # Pass request.FILES to handle file uploads
        form = ExpenseForm(request.POST, request.FILES, instance=expense)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                f'Transaction "{expense.title}" updated successfully!'
            )
            return redirect('transactions')
        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        # Pre-fill the form with the existing transaction data
        form = ExpenseForm(instance=expense)

    context = {
        'form': form,
        'expense': expense,
        'page_title': 'Edit Transaction',
    }

    return render(request, 'edit_transaction.html', context)


@login_required
def delete_transaction(request, transaction_id):
    """
    Delete a transaction.

    Security:
    - Only accepts POST requests (not GET) to prevent accidental deletion
      via URL manipulation.
    - get_object_or_404 with user=request.user prevents deleting another
      user's transactions.
    """
    if request.method == 'POST':
        # Only delete if the transaction belongs to the current user
        expense = get_object_or_404(Expense, id=transaction_id, user=request.user)
        title = expense.title
        expense.delete()

        messages.success(request, f'Transaction "{title}" deleted successfully.')
    else:
        messages.error(request, 'Invalid request method.')

    return redirect('transactions')


# ==============================================================
# REPORTS VIEW
# ==============================================================

@login_required
def reports_view(request):
    """
    Financial reports page.

    Shows:
    - Monthly income/expense totals for selected month/year
    - Category-wise expense breakdown
    - Monthly transaction summary (count + amounts)
    - 12-month overview using raw SQL
    - Year-over-year comparison data
    """
    today = date.today()

    # Allow user to select a specific month and year for the report
    try:
        selected_year = int(request.GET.get('year', today.year))
    except ValueError:
        selected_year = today.year

    try:
        selected_month = int(request.GET.get('month', today.month))
        if selected_month < 1 or selected_month > 12:
            selected_month = today.month
    except ValueError:
        selected_month = today.month

    # Monthly summary for selected period
    monthly = get_monthly_summary(request.user, selected_year, selected_month)

    # Category breakdown for selected month
    category_data = get_category_breakdown(request.user, selected_year, selected_month)

    # Individual transactions for selected month (for detail table)
    monthly_transactions = Expense.objects.filter(
        user=request.user,
        date__year=selected_year,
        date__month=selected_month,
    ).order_by('-date')

    # --- Raw SQL for 12-month annual overview ---
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                MONTH(date) as month_num,
                MONTHNAME(date) as month_name,
                COUNT(*) as transaction_count,
                SUM(CASE WHEN transaction_type = 'income' THEN amount ELSE 0 END) as total_income,
                SUM(CASE WHEN transaction_type = 'expense' THEN amount ELSE 0 END) as total_expenses,
                SUM(CASE WHEN transaction_type = 'income' THEN amount ELSE -amount END) as net_balance
            FROM tracker_expense
            WHERE user_id = %s AND YEAR(date) = %s
            GROUP BY MONTH(date), MONTHNAME(date)
            ORDER BY month_num ASC
        """, [request.user.id, selected_year])

        columns = [col[0] for col in cursor.description]
        annual_summary = [dict(zip(columns, row)) for row in cursor.fetchall()]

    # --- Year-over-year comparison ---
    prev_year = selected_year - 1
    with connection.cursor() as cursor:
        cursor.execute("""
            SELECT 
                MONTH(date) as month_num,
                MONTHNAME(date) as month_name,
                SUM(CASE WHEN transaction_type = 'income' THEN amount ELSE 0 END) as total_income,
                SUM(CASE WHEN transaction_type = 'expense' THEN amount ELSE 0 END) as total_expenses
            FROM tracker_expense
            WHERE user_id = %s AND YEAR(date) = %s
            GROUP BY MONTH(date), MONTHNAME(date)
            ORDER BY month_num ASC
        """, [request.user.id, prev_year])

        columns = [col[0] for col in cursor.description]
        prev_year_summary = [dict(zip(columns, row)) for row in cursor.fetchall()]

    # Compare current month vs same month last year
    curr_month_income = monthly.get('monthly_income', Decimal('0'))
    curr_month_expenses = monthly.get('monthly_expenses', Decimal('0'))

    prev_year_month_data = next(
        (row for row in prev_year_summary if row['month_num'] == selected_month),
        None
    )

    yoy_comparison = {
        'prev_year': prev_year,
        'curr_year': selected_year,
        'prev_income': Decimal(str(prev_year_month_data['total_income'])) if prev_year_month_data else Decimal('0'),
        'prev_expenses': Decimal(str(prev_year_month_data['total_expenses'])) if prev_year_month_data else Decimal('0'),
        'curr_income': curr_month_income,
        'curr_expenses': curr_month_expenses,
        'prev_year_annual': prev_year_summary,
    }

    # Build year options (last 5 years) for the year selector dropdown
    year_options = list(range(today.year - 4, today.year + 1))

    # Month options for the month selector dropdown
    # Sync budget alerts for this month/year
    services.sync_budget_alerts(request.user, selected_month, selected_year)

    month_options = [(i, calendar.month_name[i]) for i in range(1, 13)]

    context = {
        **monthly,
        'category_data': category_data,
        'monthly_transactions': monthly_transactions,
        'annual_summary': annual_summary,
        'yoy_comparison': yoy_comparison,
        'selected_year': selected_year,
        'selected_month': selected_month,
        'year_options': year_options,
        'month_options': month_options,
        'page_title': 'Reports',
    }

    return render(request, 'reports.html', context)


# ==============================================================
# BUDGET VIEWS
# ==============================================================

@login_required
def budget_list_view(request):
    """
    List the logged-in user's budgets for a selected month/year.
    Shows spending progress per category using services.get_budget_spending().
    GET only.
    """
    today = date.today()

    try:
        selected_month = int(request.GET.get('month', today.month))
        if not (1 <= selected_month <= 12):
            selected_month = today.month
    except ValueError:
        selected_month = today.month

    try:
        selected_year = int(request.GET.get('year', today.year))
    except ValueError:
        selected_year = today.year

    budgets = Budget.objects.filter(
        user=request.user,
        month=selected_month,
        year=selected_year,
    )

    spending = services.get_budget_spending(request.user, selected_month, selected_year)

    budget_data = []
    for budget in budgets:
        spent = spending.get(budget.category, Decimal('0.00'))
        status = services.calculate_budget_status(budget, spent)
        budget_data.append({
            'budget': budget,
            **status,
        })

    # Sync budget alerts for this month/year
    services.sync_budget_alerts(request.user, selected_month, selected_year)

    # Sync budget alerts for this month/year
    services.sync_budget_alerts(request.user, selected_month, selected_year)

    month_options = [(i, calendar.month_name[i]) for i in range(1, 13)]
    year_options = list(range(today.year - 2, today.year + 2))

    context = {
        'budget_data': budget_data,
        'selected_month': selected_month,
        'selected_year': selected_year,
        'month_options': month_options,
        'year_options': year_options,
        'month_name': calendar.month_name[selected_month],
        'page_title': 'Budgets',
        'active_alerts': services.active_budget_alerts(request.user, selected_month, selected_year),
    }

    return render(request, 'budgets/budget_list.html', context)


@login_required
def budget_add_view(request):
    """
    Create a new Budget entry.
    Prevents duplicate budgets (same user/category/month/year) by catching IntegrityError.
    GET/POST.
    """
    today = date.today()

    if request.method == 'POST':
        form = BudgetForm(request.POST)

        if form.is_valid():
            try:
                budget = form.save(commit=False)
                budget.user = request.user
                budget.save()
                messages.success(request, f'Budget for "{budget.get_category_display()}" added successfully!')
                return redirect('budget_list')
            except IntegrityError:
                messages.error(
                    request,
                    'A budget for this category, month, and year already exists. '
                    'Please edit the existing budget instead.'
                )
        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        # Pre-fill with current month and year
        form = BudgetForm(initial={'month': today.month, 'year': today.year})

    context = {
        'form': form,
        'page_title': 'Add Budget',
    }

    return render(request, 'budgets/budget_form.html', context)


@login_required
def budget_edit_view(request, budget_id):
    """
    Edit an existing Budget. Security: only the owner can edit.
    GET/POST.
    """
    budget = get_object_or_404(Budget, id=budget_id, user=request.user)

    if request.method == 'POST':
        form = BudgetForm(request.POST, instance=budget)

        if form.is_valid():
            try:
                form.save()
                messages.success(request, f'Budget updated successfully!')
                return redirect('budget_list')
            except IntegrityError:
                messages.error(
                    request,
                    'A budget for this category, month, and year already exists.'
                )
        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        form = BudgetForm(instance=budget)

    context = {
        'form': form,
        'budget': budget,
        'page_title': 'Edit Budget',
    }

    return render(request, 'budgets/budget_form.html', context)


@login_required
def budget_delete_view(request, budget_id):
    """
    Delete a Budget. POST only. Security: only the owner can delete.
    """
    if request.method == 'POST':
        budget = get_object_or_404(Budget, id=budget_id, user=request.user)
        category_display = budget.get_category_display()
        budget.delete()
        messages.success(request, f'Budget for "{category_display}" deleted successfully.')
    else:
        messages.error(request, 'Invalid request method.')

    return redirect('budget_list')


# ==============================================================
# RECURRING TRANSACTION VIEWS
# ==============================================================

@login_required
def recurring_list_view(request):
    """
    List all recurring transactions for the logged-in user.
    GET only.
    """
    recurring_transactions = RecurringTransaction.objects.filter(user=request.user)

    # Separate active and inactive
    active = recurring_transactions.filter(is_active=True)
    inactive = recurring_transactions.filter(is_active=False)

    context = {
        'active_recurring': active,
        'inactive_recurring': inactive,
        'total_count': recurring_transactions.count(),
        'page_title': 'Recurring Transactions',
    }

    return render(request, 'recurring/recurring_list.html', context)


@login_required
def recurring_add_view(request):
    """
    Create a new RecurringTransaction.
    GET/POST.
    """
    if request.method == 'POST':
        form = RecurringTransactionForm(request.POST)

        if form.is_valid():
            recurring = form.save(commit=False)
            recurring.user = request.user
            recurring.save()
            messages.success(request, f'Recurring transaction "{recurring.title}" created successfully!')
            return redirect('recurring_list')
        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        form = RecurringTransactionForm(initial={'start_date': date.today(), 'next_due_date': date.today()})

    context = {
        'form': form,
        'page_title': 'Add Recurring Transaction',
    }

    return render(request, 'recurring/recurring_form.html', context)


@login_required
def recurring_edit_view(request, recurring_id):
    """
    Edit an existing RecurringTransaction. Security: only the owner can edit.
    GET/POST.
    """
    recurring = get_object_or_404(RecurringTransaction, id=recurring_id, user=request.user)

    if request.method == 'POST':
        form = RecurringTransactionForm(request.POST, instance=recurring)

        if form.is_valid():
            form.save()
            messages.success(request, f'Recurring transaction "{recurring.title}" updated successfully!')
            return redirect('recurring_list')
        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        form = RecurringTransactionForm(instance=recurring)

    context = {
        'form': form,
        'recurring': recurring,
        'page_title': 'Edit Recurring Transaction',
    }

    return render(request, 'recurring/recurring_form.html', context)


@login_required
def recurring_delete_view(request, recurring_id):
    """
    Delete a RecurringTransaction. POST only. Security: only the owner can delete.
    """
    if request.method == 'POST':
        recurring = get_object_or_404(RecurringTransaction, id=recurring_id, user=request.user)
        title = recurring.title
        recurring.delete()
        messages.success(request, f'Recurring transaction "{title}" deleted successfully.')
    else:
        messages.error(request, 'Invalid request method.')

    return redirect('recurring_list')


@login_required
def recurring_toggle_view(request, recurring_id):
    """
    Toggle the is_active status of a RecurringTransaction.
    POST only. Security: only the owner can toggle.
    """
    if request.method == 'POST':
        recurring = get_object_or_404(RecurringTransaction, id=recurring_id, user=request.user)
        recurring.is_active = not recurring.is_active
        recurring.save(update_fields=['is_active'])
        status_text = 'activated' if recurring.is_active else 'deactivated'
        messages.success(request, f'Recurring transaction "{recurring.title}" {status_text}.')
    else:
        messages.error(request, 'Invalid request method.')

    return redirect('recurring_list')


# ==============================================================
# FINANCIAL GOAL VIEWS
# ==============================================================

@login_required
def goals_list_view(request):
    """
    List all financial goals for the logged-in user with progress data.
    GET only.
    """
    goals = FinancialGoal.objects.filter(user=request.user)

    goals_data = []
    for goal in goals:
        goals_data.append({
            'goal': goal,
            'total_saved': goal.total_saved,
            'remaining': goal.remaining,
            'progress_percentage': goal.progress_percentage,
        })

    context = {
        'goals_data': goals_data,
        'total_goals': goals.count(),
        'page_title': 'Financial Goals',
    }

    return render(request, 'goals/goals_list.html', context)


@login_required
def goal_add_view(request):
    """
    Create a new FinancialGoal.
    GET/POST.
    """
    if request.method == 'POST':
        form = FinancialGoalForm(request.POST)

        if form.is_valid():
            goal = form.save(commit=False)
            goal.user = request.user
            goal.save()
            messages.success(request, f'Goal "{goal.title}" created successfully!')
            return redirect('goals_list')
        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        form = FinancialGoalForm()

    context = {
        'form': form,
        'page_title': 'Add Financial Goal',
    }

    return render(request, 'goals/goal_form.html', context)


@login_required
def goal_edit_view(request, goal_id):
    """
    Edit an existing FinancialGoal. Security: only the owner can edit.
    GET/POST.
    """
    goal = get_object_or_404(FinancialGoal, id=goal_id, user=request.user)

    if request.method == 'POST':
        form = FinancialGoalForm(request.POST, instance=goal)

        if form.is_valid():
            form.save()
            messages.success(request, f'Goal "{goal.title}" updated successfully!')
            return redirect('goals_list')
        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        form = FinancialGoalForm(instance=goal)

    context = {
        'form': form,
        'goal': goal,
        'page_title': 'Edit Financial Goal',
    }

    return render(request, 'goals/goal_form.html', context)


@login_required
def goal_delete_view(request, goal_id):
    """
    Delete a FinancialGoal. POST only. Security: only the owner can delete.
    """
    if request.method == 'POST':
        goal = get_object_or_404(FinancialGoal, id=goal_id, user=request.user)
        title = goal.title
        goal.delete()
        messages.success(request, f'Goal "{title}" deleted successfully.')
    else:
        messages.error(request, 'Invalid request method.')

    return redirect('goals_list')


@login_required
def goal_contribute_view(request, goal_id):
    """
    Add a contribution to a FinancialGoal. POST only.
    Security: only the goal owner can contribute.
    Automatically marks goal as completed if target is reached.
    """
    if request.method == 'POST':
        goal = get_object_or_404(FinancialGoal, id=goal_id, user=request.user)
        form = GoalContributionForm(request.POST)

        if form.is_valid():
            contribution = form.save(commit=False)
            contribution.goal = goal
            contribution.save()

            # Auto-complete goal if target is reached
            if goal.total_saved >= goal.target_amount and goal.status == 'active':
                goal.status = 'completed'
                goal.save(update_fields=['status'])
                messages.success(
                    request,
                    f'Contribution of ₹{contribution.amount} added! 🎉 Congratulations — goal "{goal.title}" is now complete!'
                )
            else:
                messages.success(
                    request,
                    f'Contribution of ₹{contribution.amount} added to "{goal.title}" successfully!'
                )
        else:
            messages.error(request, 'Invalid contribution data. Please check the form.')

    else:
        messages.error(request, 'Invalid request method.')

    return redirect('goals_list')


# ==============================================================
# CSV EXPORT / IMPORT VIEWS
# ==============================================================

@login_required
def csv_export_view(request):
    """
    Export user's transactions as a CSV file.
    Supports filtering by ?type=income/expense, ?date_from=YYYY-MM-DD, ?date_to=YYYY-MM-DD.
    Returns an HttpResponse with text/csv content type and an attachment header.
    """
    transactions = Expense.objects.filter(user=request.user)

    # --- Filters ---
    export_type = request.GET.get('type', '').strip()
    if export_type in ['income', 'expense']:
        transactions = transactions.filter(transaction_type=export_type)

    date_from = request.GET.get('date_from', '').strip()
    date_to = request.GET.get('date_to', '').strip()

    if date_from:
        try:
            transactions = transactions.filter(date__gte=date_from)
        except ValueError:
            pass

    if date_to:
        try:
            transactions = transactions.filter(date__lte=date_to)
        except ValueError:
            pass

    transactions = transactions.order_by('-date', '-created_at')

    # --- Build CSV response ---
    filename = f'transactions_{date.today().isoformat()}.csv'
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'

    writer = csv.writer(response)
    # Header row
    writer.writerow(['ID', 'Title', 'Amount', 'Type', 'Category', 'Date', 'Description', 'Created At'])

    for t in transactions:
        writer.writerow([
            t.id,
            t.title,
            t.amount,
            t.transaction_type,
            t.category,
            t.date.isoformat(),
            t.description or '',
            t.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        ])

    return response


@login_required
def csv_import_view(request):
    """
    Import transactions from a CSV file.
    
    GET  → show upload form (or preview if data is in session)
    POST → handle file upload → validate → store preview in session
           OR confirm import (when ?confirm=1) → create transactions atomically
    
    Uses transaction.atomic() for safe import.
    """
    if request.method == 'POST':
        # --- CONFIRM IMPORT STEP ---
        if request.POST.get('confirm') == '1':
            preview_rows = request.session.get('csv_import_preview', [])
            if not preview_rows:
                messages.error(request, 'No data to import. Please upload a CSV file.')
                return redirect('csv_import')

            imported_count = 0
            errors = []

            try:
                with transaction.atomic():
                    for idx, row in enumerate(preview_rows, start=1):
                        try:
                            expense = Expense(
                                user=request.user,
                                title=row['title'],
                                amount=Decimal(str(row['amount'])),
                                transaction_type=row['transaction_type'],
                                category=row['category'],
                                date=date.fromisoformat(row['date']),
                                description=row.get('description', ''),
                            )
                            expense.full_clean()
                            expense.save()
                            imported_count += 1
                        except Exception as e:
                            errors.append(f'Row {idx}: {str(e)}')
                            raise  # Re-raise to trigger rollback

            except Exception:
                request.session.pop('csv_import_preview', None)
                messages.error(request, f'Import failed: {"; ".join(errors[:5])}')
                return redirect('csv_import')

            request.session.pop('csv_import_preview', None)
            messages.success(request, f'Successfully imported {imported_count} transaction(s)!')
            return redirect('transactions')

        # --- CANCEL IMPORT ---
        if request.POST.get('cancel') == '1':
            request.session.pop('csv_import_preview', None)
            messages.info(request, 'Import cancelled.')
            return redirect('csv_import')

        # --- UPLOAD AND PREVIEW STEP ---
        form = CSVImportForm(request.POST, request.FILES)

        if form.is_valid():
            csv_file = form.cleaned_data['csv_file']

            try:
                decoded = csv_file.read().decode('utf-8-sig')
                reader = csv.DictReader(io.StringIO(decoded))

                valid_types = ['income', 'expense']
                valid_categories = [c[0] for c in Expense.CATEGORY_CHOICES]

                preview_rows = []
                row_errors = []

                for idx, row in enumerate(reader, start=1):
                    # Normalize keys
                    row = {k.strip().lower(): v.strip() for k, v in row.items()}

                    title = row.get('title', '').strip()
                    amount_str = row.get('amount', '').strip()
                    t_type = row.get('transaction_type', row.get('type', '')).strip().lower()
                    category = row.get('category', '').strip().lower()
                    date_str = row.get('date', '').strip()
                    description = row.get('description', '').strip()

                    # Validate
                    if not title:
                        row_errors.append(f'Row {idx}: Missing title.')
                        continue
                    try:
                        amount = Decimal(amount_str)
                        if amount <= 0:
                            raise ValueError
                    except (InvalidOperation, ValueError):
                        row_errors.append(f'Row {idx}: Invalid amount "{amount_str}".')
                        continue
                    if t_type not in valid_types:
                        row_errors.append(f'Row {idx}: Invalid transaction_type "{t_type}".')
                        continue
                    if category not in valid_categories:
                        row_errors.append(f'Row {idx}: Invalid category "{category}".')
                        continue
                    try:
                        date.fromisoformat(date_str)
                    except ValueError:
                        row_errors.append(f'Row {idx}: Invalid date "{date_str}" (expected YYYY-MM-DD).')
                        continue

                    preview_rows.append({
                        'title': title,
                        'amount': str(amount),
                        'transaction_type': t_type,
                        'category': category,
                        'date': date_str,
                        'description': description,
                    })

                if row_errors:
                    for err in row_errors[:10]:
                        messages.warning(request, err)

                if not preview_rows:
                    messages.error(request, 'No valid rows found in the CSV file.')
                    return render(request, 'csv/csv_import.html', {'form': form, 'page_title': 'Import CSV'})

                # Store preview in session
                request.session['csv_import_preview'] = preview_rows
                messages.info(request, f'{len(preview_rows)} row(s) ready to import. Please review and confirm.')

                context = {
                    'preview_rows': preview_rows,
                    'row_errors': row_errors,
                    'page_title': 'Import CSV – Preview',
                }
                return render(request, 'csv/csv_import_preview.html', context)

            except UnicodeDecodeError:
                messages.error(request, 'Could not decode the file. Please ensure it is UTF-8 encoded.')

        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        # Clear any stale preview
        request.session.pop('csv_import_preview', None)
        form = CSVImportForm()

    context = {
        'form': form,
        'category_choices': Expense.CATEGORY_CHOICES,
        'page_title': 'Import CSV',
    }

    return render(request, 'csv/csv_import.html', context)


# ==============================================================
# PROFILE VIEWS
# ==============================================================

@login_required
def profile_view(request):
    """
    View and update the logged-in user's profile (first_name, last_name, email).
    GET/POST.
    """
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user)

        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        form = ProfileUpdateForm(instance=request.user)

    # Account statistics
    user_transactions = Expense.objects.filter(user=request.user)
    total_income = user_transactions.filter(transaction_type='income').aggregate(total=Sum('amount'))['total'] or Decimal('0')
    total_expenses = user_transactions.filter(transaction_type='expense').aggregate(total=Sum('amount'))['total'] or Decimal('0')
    total_income_count = user_transactions.filter(transaction_type='income').count()
    stats = {
        'total_transactions': user_transactions.count(),
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': total_income - total_expenses,
        'total_income_count': total_income_count,
    }

    context = {
        'profile_form': form,
        'stats': stats,
        'page_title': 'My Profile',
    }

    return render(request, 'profile/profile.html', context)


@login_required
def change_password_view(request):
    """
    Allow the logged-in user to change their password.
    Uses Django's built-in PasswordChangeForm.
    Calls update_session_auth_hash() to prevent logout after password change.
    GET/POST.
    """
    if request.method == 'POST':
        form = PasswordChangeForm(request.user, request.POST)

        if form.is_valid():
            user = form.save()
            # Keep the user logged in after password change
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password was changed successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'Please correct the errors below.')

    else:
        form = PasswordChangeForm(request.user)

    context = {
        'form': form,
        'page_title': 'Change Password',
    }

    return render(request, 'profile/change_password.html', context)


# ==============================================================
# API VIEWS
# ==============================================================

@login_required
def forecast_view(request):
    """
    API endpoint that returns JSON data for the spending forecast chart.
    Uses services.get_spending_forecast() to calculate last 6 months + next 2 months.
    Returns JsonResponse.
    """
    forecast_data = services.get_spending_forecast(request.user)
    return JsonResponse({'forecast': forecast_data}, safe=True)
