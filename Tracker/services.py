"""
Business logic for FinTrack.

Views stay thin. Money math, budget alerts, recurring generation,
forecasts and report comparisons live here and run on the server.
"""

from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
import calendar

from django.db import IntegrityError, transaction
from django.db.models import Sum

from .models import Budget, BudgetAlert, Expense, RecurringTransaction


ZERO = Decimal('0.00')
MONEY = Decimal('0.01')


def money(value):
    """Quantise a number to currency cents."""
    if value is None:
        return ZERO
    return Decimal(value).quantize(MONEY, rounding=ROUND_HALF_UP)


def category_label(key):
    return dict(Expense.CATEGORY_CHOICES).get(key, str(key).replace('_', ' ').title())


def percent_change(current, previous):
    """
    Percentage change from previous to current.
    Returns None when the previous value is zero so callers do not
    divide by zero or invent a percentage.
    """
    current = Decimal(current or 0)
    previous = Decimal(previous or 0)
    if previous == 0:
        return None
    return round(float((current - previous) / previous * 100), 1)


def shift_month(year, month, delta):
    """Move a calendar month by delta months. delta may be negative."""
    index = (year * 12 + (month - 1)) + delta
    return index // 12, index % 12 + 1


def add_months(current, months, anchor_day):
    """
    Add calendar months and keep the original day of month when it exists.
    31 January + 1 month in a non-leap year becomes 28 February.
    The following month returns to the 31st because anchor_day is preserved.
    """
    year, month = shift_month(current.year, current.month, months)
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(anchor_day, last_day))


def advance_due_date(current, frequency, anchor_day):
    """Return the next due date after current for a recurring schedule."""
    if frequency == 'daily':
        return current + timedelta(days=1)
    if frequency == 'weekly':
        return current + timedelta(weeks=1)
    if frequency == 'yearly':
        return add_months(current, 12, anchor_day)
    return add_months(current, 1, anchor_day)


def month_totals(user, year, month):
    """Income, expenses and savings for one user and one calendar month."""
    rows = (
        Expense.objects.filter(user=user, date__year=year, date__month=month)
        .values('transaction_type')
        .annotate(total=Sum('amount'))
    )
    income = ZERO
    expenses = ZERO
    for row in rows:
        if row['transaction_type'] == 'income':
            income = row['total'] or ZERO
        elif row['transaction_type'] == 'expense':
            expenses = row['total'] or ZERO
    savings = income - expenses
    rate = None
    if income > 0:
        rate = round(float((savings / income) * 100), 1)
    return {
        'income': income,
        'expenses': expenses,
        'savings': savings,
        'savings_rate': rate,
    }


def compare_months(user, year, month):
    """Current month against the previous calendar month."""
    prev_year, prev_month = shift_month(year, month, -1)
    current = month_totals(user, year, month)
    previous = month_totals(user, prev_year, prev_month)
    return {
        'prev_year': prev_year,
        'prev_month': prev_month,
        'prev_label': f'{calendar.month_name[prev_month]} {prev_year}',
        'curr_label': f'{calendar.month_name[month]} {year}',
        'prev_income': previous['income'],
        'curr_income': current['income'],
        'income_change': percent_change(current['income'], previous['income']),
        'prev_expenses': previous['expenses'],
        'curr_expenses': current['expenses'],
        'expense_change': percent_change(current['expenses'], previous['expenses']),
        'prev_savings': previous['savings'],
        'curr_savings': current['savings'],
        'savings_change': percent_change(current['savings'], previous['savings']),
    }


def get_budget_spending(user, month, year):
    """Expense totals by category for one month. Income is ignored."""
    rows = (
        Expense.objects.filter(
            user=user,
            transaction_type='expense',
            date__month=month,
            date__year=year,
        )
        .values('category')
        .annotate(total=Sum('amount'))
    )
    return {row['category']: row['total'] for row in rows}


def calculate_budget_status(budget, spent_amount):
    """
    Usage bands:
      below 60%  normal
      60–79%     warning
      80–99%     high
      100%+      exceeded
    """
    spent = spent_amount if spent_amount is not None else ZERO
    limit = budget.amount or ZERO
    remaining = limit - spent
    raw_pct = float((spent / limit) * 100) if limit else 0.0
    percentage = round(raw_pct, 1)

    if raw_pct >= 100:
        status_class = 'progress-exceeded'
    elif raw_pct >= 80:
        status_class = 'progress-high'
    elif raw_pct >= 60:
        status_class = 'progress-warning'
    else:
        status_class = 'progress-normal'

    return {
        'spent': spent,
        'remaining': remaining,
        'percentage': percentage,
        'bar_width': min(percentage, 100),
        'status_class': status_class,
    }


def budget_rows(user, month, year):
    """Budgets for a month with spending figures attached."""
    budgets = Budget.objects.filter(user=user, month=month, year=year)
    spending = get_budget_spending(user, month, year)
    rows = []
    total_limit = ZERO
    total_spent = ZERO
    for budget in budgets:
        spent = spending.get(budget.category, ZERO)
        status = calculate_budget_status(budget, spent)
        total_limit += budget.amount
        total_spent += spent
        rows.append({
            'budget': budget,
            'id': budget.id,
            'category': budget.category,
            'category_display': budget.get_category_display(),
            'amount': budget.amount,
            'spent': status['spent'],
            'remaining': status['remaining'],
            'percentage': status['percentage'],
            'spent_pct': status['bar_width'],
            'status_class': status['status_class'],
        })
    utilisation = None
    if total_limit > 0:
        utilisation = round(float((total_spent / total_limit) * 100), 1)
    return rows, utilisation


def sync_budget_alerts(user, month, year):
    """
    Create at most one new alert per threshold. If spending moves from
    80% to over the limit, the older undismissed alert is closed so the
    dashboard shows the current threshold once.
    """
    rows, _utilisation = budget_rows(user, month, year)
    for row in rows:
        pct = row['percentage']
        if pct > 100:
            level = BudgetAlert.LEVEL_EXCEEDED
            message = (
                f"{row['category_display']} is over budget: "
                f"₹{row['spent']} spent of ₹{row['amount']}."
            )
        elif pct >= 100:
            level = BudgetAlert.LEVEL_REACHED
            message = (
                f"{row['category_display']} has reached 100% of its "
                f"₹{row['amount']} budget."
            )
        elif pct >= 80:
            level = BudgetAlert.LEVEL_WARNING
            message = (
                f"{row['category_display']} has reached {pct}% of its "
                f"₹{row['amount']} budget (₹{row['spent']} spent)."
            )
        else:
            continue

        alert, created = BudgetAlert.objects.get_or_create(
            user=user,
            category=row['category'],
            month=month,
            year=year,
            level=level,
            defaults={'budget': row['budget'], 'message': message[:255]},
        )
        if created:
            BudgetAlert.objects.filter(
                user=user,
                category=row['category'],
                month=month,
                year=year,
                is_dismissed=False,
            ).exclude(pk=alert.pk).update(is_dismissed=True)


def active_budget_alerts(user, month, year):
    return BudgetAlert.objects.filter(
        user=user,
        month=month,
        year=year,
        is_dismissed=False,
    ).select_related('budget')


def generate_financial_insights(user, month, year):
    """Rule-based notes from this user's own records. Never invented numbers."""
    insights = []
    current = month_totals(user, year, month)
    previous_year, previous_month = shift_month(year, month, -1)
    previous = month_totals(user, previous_year, previous_month)
    spending = get_budget_spending(user, month, year)
    previous_spending = get_budget_spending(user, previous_month, previous_year)

    if current['income'] > 0:
        if current['savings'] > 0:
            insights.append(
                f"Your savings rate is {current['savings_rate']}% "
                f"(₹{current['savings']} saved in {calendar.month_name[month]})."
            )
        elif current['savings'] < 0:
            insights.append(
                f"Expenses exceeded income by ₹{abs(current['savings'])} "
                f"in {calendar.month_name[month]}."
            )
        else:
            insights.append(
                f"Income and expenses are equal in {calendar.month_name[month]}."
            )
    elif current['expenses'] > 0:
        insights.append(
            f"No income is recorded for {calendar.month_name[month]}, "
            f"so a savings rate cannot be calculated."
        )

    if spending:
        top_key = max(spending, key=lambda key: spending[key])
        insights.append(
            f"{category_label(top_key)} is your highest spending category "
            f"at ₹{spending[top_key]}."
        )
        for key, amount in spending.items():
            prev_amount = previous_spending.get(key) or ZERO
            if prev_amount > 0:
                change = percent_change(amount, prev_amount)
                if change is not None and change >= 20:
                    insights.append(
                        f"Your {category_label(key).lower()} spending increased by {change}%."
                    )
                elif change is not None and change <= -20:
                    insights.append(
                        f"Your {category_label(key).lower()} spending decreased by {abs(change)}%."
                    )

    expense_change = percent_change(current['expenses'], previous['expenses'])
    if expense_change is not None and current['expenses'] != previous['expenses']:
        difference = current['expenses'] - previous['expenses']
        if difference < 0:
            insights.append(
                f"Your expenses decreased by ₹{abs(difference)} compared with "
                f"{calendar.month_name[previous_month]}."
            )
        elif expense_change > 0:
            insights.append(
                f"Your expenses increased by {expense_change}% compared with "
                f"{calendar.month_name[previous_month]}."
            )

    rows, _utilisation = budget_rows(user, month, year)
    for row in rows:
        if row['percentage'] > 100:
            insights.append(
                f"You have exceeded your {row['category_display'].lower()} budget."
            )
        elif row['percentage'] >= 80:
            insights.append(
                f"Your {row['category_display'].lower()} budget is {row['percentage']}% used."
            )

    if not insights:
        insights.append(
            f"No transactions are recorded for {calendar.month_name[month]} {year} yet."
        )
    return insights


def highest_expense_category(user, year, month=None):
    """Category with the largest expense total. None when there are no expenses."""
    queryset = Expense.objects.filter(user=user, transaction_type='expense', date__year=year)
    if month:
        queryset = queryset.filter(date__month=month)
    row = (
        queryset.values('category')
        .annotate(total=Sum('amount'))
        .order_by('-total')
        .first()
    )
    if not row:
        return None
    return {
        'category': row['category'],
        'category_display': category_label(row['category']),
        'total': row['total'],
    }


def _monthly_expense_series(user, end_year, end_month, count):
    """Expense totals for `count` months ending at end_year/end_month. Missing months are 0."""
    points = []
    for offset in range(count - 1, -1, -1):
        year, month = shift_month(end_year, end_month, -offset)
        total = (
            Expense.objects.filter(
                user=user,
                transaction_type='expense',
                date__year=year,
                date__month=month,
            ).aggregate(total=Sum('amount'))['total']
        )
        points.append({
            'year': year,
            'month': month,
            'month_name': f'{calendar.month_abbr[month]} {year}',
            'historical': float(total or 0),
            'had_expenses': total is not None,
        })
    return points


def get_spending_forecast(user, history_months=6, predict_months=2):
    """
    Ordinary least-squares line through monthly expense totals.

    y = intercept + slope * x, where x is the month index.
    Months with no expenses are included as zero so gaps stay on the timeline.
    Fewer than three months that actually contain expenses is not enough
    to draw a line, and no estimate is returned in that case.

    Predictions are estimates, not guarantees. The current month is included
    in the history and may still be incomplete.
    """
    today = date.today()
    history = _monthly_expense_series(user, today.year, today.month, history_months)
    observed = [point for point in history if point['had_expenses']]

    base_points = [
        {
            'month_name': point['month_name'],
            'historical': point['historical'],
            'forecast': None,
            'is_estimate': False,
        }
        for point in history
    ]

    if len(observed) < 3:
        return {
            'sufficient': False,
            'method': '',
            'message': (
                'At least three months with recorded expenses are required '
                'before an estimate is shown.'
            ),
            'points': base_points,
        }

    xs = list(range(len(history)))
    ys = [point['historical'] for point in history]
    n = len(xs)
    x_mean = sum(xs) / n
    y_mean = sum(ys) / n
    denominator = sum((x - x_mean) ** 2 for x in xs)
    slope = 0.0 if denominator == 0 else sum((x - x_mean) * (y - y_mean) for x, y in zip(xs, ys)) / denominator
    intercept = y_mean - slope * x_mean

    points = list(base_points)
    for step in range(1, predict_months + 1):
        year, month = shift_month(today.year, today.month, step)
        estimate = intercept + slope * (n - 1 + step)
        if estimate < 0:
            estimate = 0.0
        points.append({
            'month_name': f'{calendar.month_abbr[month]} {year}',
            'historical': None,
            'forecast': round(estimate, 2),
            'is_estimate': True,
        })

    return {
        'sufficient': True,
        'method': 'Linear trend (least squares) on monthly expense totals',
        'message': 'Shaded values are estimates based on your recorded history.',
        'points': points,
    }


def trend_for_chart(user, end_year, end_month, count=6):
    """Income and expense totals for the canvas trend chart."""
    series = []
    for offset in range(count - 1, -1, -1):
        year, month = shift_month(end_year, end_month, -offset)
        totals = month_totals(user, year, month)
        series.append({
            'month_name': calendar.month_abbr[month],
            'year': year,
            'income': float(totals['income']),
            'expenses': float(totals['expenses']),
        })
    return series


def generate_due_transactions(today=None, user=None):
    """
    Create Expense rows for due recurring schedules and move next_due_date forward.

    Pass user to limit the run to one account. Duplicate protection is the
    (recurring_source, date) pair, enforced again by the database constraint.
    Missed periods are generated in order, up to 366 periods per schedule.
    """
    today = today or date.today()
    queryset = RecurringTransaction.objects.filter(is_active=True).select_related('user')
    if user is not None:
        queryset = queryset.filter(user=user)

    created_count = 0
    skipped_count = 0

    for schedule in queryset:
        with transaction.atomic():
            # Lock the schedule row for this transaction.
            schedule = (
                RecurringTransaction.objects.select_for_update()
                .get(pk=schedule.pk)
            )
            if not schedule.is_active:
                continue
            steps = 0
            while schedule.next_due_date <= today and steps < 366:
                steps += 1
                due = schedule.next_due_date
                if schedule.end_date is not None and due > schedule.end_date:
                    schedule.is_active = False
                    schedule.save(update_fields=['is_active'])
                    break

                already = Expense.objects.filter(recurring_source=schedule, date=due).exists()
                if already:
                    skipped_count += 1
                else:
                    try:
                        with transaction.atomic():
                            Expense.objects.create(
                                user=schedule.user,
                                title=schedule.title,
                                amount=schedule.amount,
                                transaction_type=schedule.transaction_type,
                                category=schedule.category,
                                description=(
                                    'Generated from recurring transaction'
                                    + (f': {schedule.description}' if schedule.description else '.')
                                ),
                                date=due,
                                recurring_source=schedule,
                            )
                        created_count += 1
                    except IntegrityError:
                        skipped_count += 1

                nxt = advance_due_date(due, schedule.frequency, schedule.start_date.day)
                if nxt <= due:
                    break
                schedule.next_due_date = nxt
                schedule.save(update_fields=['next_due_date'])

                if schedule.end_date is not None and schedule.next_due_date > schedule.end_date:
                    schedule.is_active = False
                    schedule.save(update_fields=['is_active'])
                    break

    return {'created': created_count, 'skipped': skipped_count}
