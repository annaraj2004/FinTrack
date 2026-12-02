"""
Admin Configuration for the Expense Tracker Application
=========================================================

Registering models here makes them accessible through the Django Admin panel
at http://127.0.0.1:8000/admin/

The admin panel lets superusers manage all data through a web interface
without writing any code.
"""

from django.contrib import admin
from .models import Expense, Budget, RecurringTransaction, FinancialGoal, GoalContribution


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    """
    Custom admin configuration for the Expense model.

    This customizes how transactions appear in the Django admin panel.
    """

    # Columns to display in the list view
    list_display = [
        'id', 'user', 'title', 'amount',
        'transaction_type', 'category', 'date', 'created_at'
    ]

    # Fields that become clickable links in the list
    list_display_links = ['id', 'title']

    # Add filter options in the right sidebar of the admin list
    list_filter = ['transaction_type', 'category', 'date', 'user']

    # Enable search in the admin list
    search_fields = ['title', 'description', 'user__username']

    # Order by most recent first
    ordering = ['-created_at']

    # Fields that cannot be edited (auto-generated)
    readonly_fields = ['created_at']

    # Fields to display in the detail/edit form
    fieldsets = (
        ('Transaction Information', {
            'fields': ('user', 'title', 'amount', 'transaction_type', 'category')
        }),
        ('Details', {
            'fields': ('description', 'receipt', 'date')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',),  # Collapsible section
        }),
    )


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    """Admin configuration for the Budget model."""

    list_display = ['id', 'user', 'category', 'amount', 'month', 'year', 'updated_at']
    list_display_links = ['id', 'category']
    list_filter = ['category', 'month', 'year', 'user']
    search_fields = ['user__username', 'category']
    ordering = ['year', 'month', 'category']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Budget Information', {
            'fields': ('user', 'category', 'amount', 'month', 'year')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )


@admin.register(RecurringTransaction)
class RecurringTransactionAdmin(admin.ModelAdmin):
    """Admin configuration for the RecurringTransaction model."""

    list_display = [
        'id', 'user', 'title', 'amount', 'transaction_type',
        'frequency', 'next_due_date', 'is_active'
    ]
    list_display_links = ['id', 'title']
    list_filter = ['transaction_type', 'frequency', 'is_active', 'category', 'user']
    search_fields = ['title', 'description', 'user__username']
    ordering = ['next_due_date']
    readonly_fields = ['created_at']

    fieldsets = (
        ('Transaction Information', {
            'fields': ('user', 'title', 'amount', 'transaction_type', 'category', 'description')
        }),
        ('Schedule', {
            'fields': ('frequency', 'start_date', 'next_due_date', 'end_date', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )


@admin.register(FinancialGoal)
class FinancialGoalAdmin(admin.ModelAdmin):
    """Admin configuration for the FinancialGoal model."""

    list_display = ['id', 'user', 'title', 'target_amount', 'target_date', 'status', 'created_at']
    list_display_links = ['id', 'title']
    list_filter = ['status', 'user']
    search_fields = ['title', 'user__username']
    ordering = ['-created_at']
    readonly_fields = ['created_at']

    fieldsets = (
        ('Goal Information', {
            'fields': ('user', 'title', 'target_amount', 'target_date', 'status')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )


@admin.register(GoalContribution)
class GoalContributionAdmin(admin.ModelAdmin):
    """Admin configuration for the GoalContribution model."""

    list_display = ['id', 'goal', 'amount', 'contribution_date', 'created_at']
    list_display_links = ['id', 'goal']
    list_filter = ['contribution_date', 'goal']
    search_fields = ['goal__title', 'note']
    ordering = ['-contribution_date']
    readonly_fields = ['created_at']

    fieldsets = (
        ('Contribution Information', {
            'fields': ('goal', 'amount', 'contribution_date', 'note')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',),
        }),
    )
