"""
Models for the Expense Tracker Application
==========================================

This file defines the database schema using Django's ORM.
Each class here maps directly to a MySQL table.
"""

from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User
from django.db.models import Sum, Q
from django.db.models import Sum


class Expense(models.Model):
    """
    Represents a single financial transaction (income or expense).

    Database Relationships:
    - user: ForeignKey to Django's built-in User model.
            One user can have many expenses (one-to-many relationship).
            on_delete=CASCADE means if a user is deleted, all their
            transactions are deleted too.

    Important fields:
    - transaction_type: Restricted to 'income' or 'expense' using choices.
    - amount: DecimalField for precise monetary arithmetic.
    - category: Free-text category like 'Food', 'Salary', 'Rent', etc.
    """

    # Choices for transaction type – restricts input to only these two values
    TRANSACTION_TYPE_CHOICES = [
        ('income', 'Income'),
        ('expense', 'Expense'),
    ]

    # Predefined categories for the dropdown selector
    CATEGORY_CHOICES = [
        # Income categories
        ('salary', 'Salary'),
        ('freelance', 'Freelance'),
        ('business', 'Business'),
        ('investment', 'Investment'),
        ('gift', 'Gift'),
        ('other_income', 'Other Income'),
        # Expense categories
        ('food', 'Food & Dining'),
        ('transport', 'Transport'),
        ('shopping', 'Shopping'),
        ('entertainment', 'Entertainment'),
        ('health', 'Health & Medical'),
        ('education', 'Education'),
        ('utilities', 'Utilities & Bills'),
        ('rent', 'Rent & Housing'),
        ('travel', 'Travel'),
        ('other_expense', 'Other Expense'),
    ]

    # Foreign key to the built-in Django User model
    # This ensures every transaction is owned by a specific user
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,   # Delete transactions when user is deleted
        related_name='expenses',    # Access user's transactions via user.expenses.all()
    )

    # Short title for the transaction (e.g., "Monthly Salary", "Grocery Shopping")
    title = models.CharField(max_length=200)

    # Monetary amount with 2 decimal places (e.g., 1500.50)
    # max_digits=10 means up to 9999999.99 can be stored
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    # Type: 'income' or 'expense'
    transaction_type = models.CharField(
        max_length=10,
        choices=TRANSACTION_TYPE_CHOICES,
    )

    # Category chosen from the predefined list
    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
    )

    # Optional longer description of the transaction
    description = models.TextField(blank=True, null=True)

    # Optional receipt image/file upload
    receipt = models.FileField(upload_to='receipts/', blank=True, null=True)

    # Set when this row was created by the recurring-transaction generator.
    # Null for transactions entered by hand. Used to prevent duplicate generation.
    recurring_source = models.ForeignKey(
        'RecurringTransaction',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='generated_expenses',
    )

    # Date when the transaction happened (not necessarily today)
    date = models.DateField()

    # Automatically set when the record is first created
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Meta options control database table behavior."""
        # Order by most recently created first (newest transactions appear at top)
        ordering = ['-created_at']
        # Add a database index on 'user' and 'date' for faster queries
        indexes = [
            models.Index(fields=['user', 'date']),
            models.Index(fields=['user', 'transaction_type']),
        ]
        constraints = [
            # Multiple hand-entered rows have a NULL source. MySQL treats
            # those NULLs as distinct, so only generated rows are unique
            # per recurring schedule and due date.
            models.UniqueConstraint(
                fields=['recurring_source', 'date'],
                name='uniq_recurring_expense_per_date',
            ),
        ]
        verbose_name = 'Transaction'
        verbose_name_plural = 'Transactions'

    def __str__(self):
        """String representation used in Django admin and shell."""
        return f"{self.title} – {self.transaction_type} – ₹{self.amount}"

    def is_income(self):
        """Helper method to check if this is an income transaction."""
        return self.transaction_type == 'income'

    def is_expense(self):
        """Helper method to check if this is an expense transaction."""
        return self.transaction_type == 'expense'

    @classmethod
    def income_category_keys(cls):
        return ['salary', 'freelance', 'business', 'investment', 'gift', 'other_income']

    @classmethod
    def expense_category_keys(cls):
        return [
            'food', 'transport', 'shopping', 'entertainment', 'health',
            'education', 'utilities', 'rent', 'travel', 'other_expense',
        ]


# ---------------------------------------------------------------------------
# Budget Model
# ---------------------------------------------------------------------------

class Budget(models.Model):
    """Monthly budget limits per expense category for a user."""

    EXPENSE_CATEGORY_CHOICES = [
        ('food', 'Food & Dining'),
        ('transport', 'Transport'),
        ('shopping', 'Shopping'),
        ('entertainment', 'Entertainment'),
        ('health', 'Health & Medical'),
        ('education', 'Education'),
        ('utilities', 'Utilities & Bills'),
        ('rent', 'Rent & Housing'),
        ('travel', 'Travel'),
        ('other_expense', 'Other Expense'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='budgets',
    )
    category = models.CharField(
        max_length=50,
        choices=EXPENSE_CATEGORY_CHOICES,
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    month = models.IntegerField()   # 1–12
    year = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['user', 'category', 'month', 'year']
        ordering = ['category']
        indexes = [
            models.Index(fields=['user', 'year', 'month']),
        ]

    def __str__(self):
        return f"{self.user.username} – {self.category} – {self.month}/{self.year} – ₹{self.amount}"


# ---------------------------------------------------------------------------
# RecurringTransaction Model
# ---------------------------------------------------------------------------

class RecurringTransaction(models.Model):
    """Represents a recurring income or expense that repeats on a schedule."""

    TRANSACTION_TYPE_CHOICES = [
        ('income', 'Income'),
        ('expense', 'Expense'),
    ]

    ALL_CATEGORY_CHOICES = [
        # Income categories
        ('salary', 'Salary'),
        ('freelance', 'Freelance'),
        ('business', 'Business'),
        ('investment', 'Investment'),
        ('gift', 'Gift'),
        ('other_income', 'Other Income'),
        # Expense categories
        ('food', 'Food & Dining'),
        ('transport', 'Transport'),
        ('shopping', 'Shopping'),
        ('entertainment', 'Entertainment'),
        ('health', 'Health & Medical'),
        ('education', 'Education'),
        ('utilities', 'Utilities & Bills'),
        ('rent', 'Rent & Housing'),
        ('travel', 'Travel'),
        ('other_expense', 'Other Expense'),
    ]

    FREQUENCY_CHOICES = [
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='recurring_transactions',
    )
    title = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_type = models.CharField(
        max_length=10,
        choices=TRANSACTION_TYPE_CHOICES,
    )
    category = models.CharField(
        max_length=50,
        choices=ALL_CATEGORY_CHOICES,
    )
    description = models.TextField(blank=True, null=True)
    frequency = models.CharField(
        max_length=10,
        choices=FREQUENCY_CHOICES,
        default='monthly',
    )
    start_date = models.DateField()
    next_due_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['next_due_date']

    def __str__(self):
        return f"{self.title} ({self.frequency}) – ₹{self.amount}"


# ---------------------------------------------------------------------------
# FinancialGoal Model
# ---------------------------------------------------------------------------

class FinancialGoal(models.Model):
    """A savings goal the user is working towards."""

    STATUS_CHOICES = [
        ('active', 'Active'),
        ('completed', 'Completed'),
        ('paused', 'Paused'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='financial_goals',
    )
    title = models.CharField(max_length=200)
    target_amount = models.DecimalField(max_digits=12, decimal_places=2)
    target_date = models.DateField(blank=True, null=True)
    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='active',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} – ₹{self.target_amount} ({self.status})"

    @property
    def total_saved(self):
        """Sum of all contributions towards this goal."""
        result = self.contributions.aggregate(total=Sum('amount'))['total']
        return result if result is not None else Decimal('0.00')

    @property
    def remaining(self):
        """Amount still needed to reach the target."""
        diff = self.target_amount - self.total_saved
        return max(diff, Decimal('0.00'))

    @property
    def progress_percentage(self):
        """Percentage of the goal achieved, capped at 100%."""
        if self.target_amount == 0:
            return 100.0
        raw = float((self.total_saved / self.target_amount) * 100)
        return min(round(raw, 1), 100.0)

    @property
    def required_monthly_savings(self):
        """
        Amount to save each month to hit the target by target_date.
        Returns 0 when the goal is already funded or has no target date.
        If the target date is this month or earlier, the full remainder is due.
        """
        from datetime import date as date_cls

        if self.remaining <= 0:
            return Decimal('0.00')
        if not self.target_date:
            return None
        today = date_cls.today()
        months = (self.target_date.year - today.year) * 12 + (self.target_date.month - today.month)
        if months < 1:
            return self.remaining
        return (self.remaining / Decimal(months)).quantize(Decimal('0.01'))


# ---------------------------------------------------------------------------
# GoalContribution Model
# ---------------------------------------------------------------------------

class GoalContribution(models.Model):
    """A single contribution (deposit) made towards a FinancialGoal."""

    goal = models.ForeignKey(
        FinancialGoal,
        on_delete=models.CASCADE,
        related_name='contributions',
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    contribution_date = models.DateField()
    note = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-contribution_date']

    def __str__(self):
        return f"₹{self.amount} → {self.goal.title} on {self.contribution_date}"


class BudgetAlert(models.Model):
    """
    One budget notification per user, category, month, year and threshold.

    A row is created the first time spending crosses 80%, 100% or goes over
    the limit. Later page loads reuse that row instead of creating another
    message, so the same alert is not invented again on every refresh.
    """

    LEVEL_WARNING = 'warning'
    LEVEL_REACHED = 'reached'
    LEVEL_EXCEEDED = 'exceeded'
    LEVEL_CHOICES = [
        (LEVEL_WARNING, '80% of budget'),
        (LEVEL_REACHED, '100% of budget'),
        (LEVEL_EXCEEDED, 'Budget exceeded'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='budget_alerts',
    )
    budget = models.ForeignKey(
        Budget,
        on_delete=models.CASCADE,
        related_name='alerts',
        null=True,
        blank=True,
    )
    category = models.CharField(max_length=50)
    month = models.IntegerField()
    year = models.IntegerField()
    level = models.CharField(max_length=10, choices=LEVEL_CHOICES)
    message = models.CharField(max_length=255)
    is_dismissed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'category', 'month', 'year', 'level']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'is_dismissed']),
        ]

    def __str__(self):
        return f"{self.user.username} {self.category} {self.month}/{self.year} {self.level}"
