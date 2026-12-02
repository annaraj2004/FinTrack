"""
URL Patterns for the Tracker Application
=========================================

This file maps URL paths to their corresponding view functions.

URL Pattern Syntax:
  path('url-pattern/', view_function, name='url-name')

The 'name' argument lets us use {% url 'name' %} in templates
and redirect('name') in views – so URLs can change without
breaking the rest of the code.
"""

from django.urls import path
from . import views

urlpatterns = [
    # --- Root URL ---
    # Redirects to dashboard (if logged in) or login page
    path('', views.home_redirect, name='home'),

    # --- Authentication ---
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # --- Dashboard ---
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # --- Transactions ---
    path('transactions/', views.transactions_view, name='transactions'),
    path('add/', views.add_transaction, name='add_transaction'),

    # <int:transaction_id> captures the integer ID from the URL
    # Example: /edit/5/ → transaction_id = 5
    path('edit/<int:transaction_id>/', views.edit_transaction, name='edit_transaction'),
    path('delete/<int:transaction_id>/', views.delete_transaction, name='delete_transaction'),

    # --- Reports ---
    path('reports/', views.reports_view, name='reports'),

    # --- Budgets ---
    path('budgets/', views.budget_list_view, name='budget_list'),
    path('budgets/add/', views.budget_add_view, name='budget_add'),
    path('budgets/edit/<int:budget_id>/', views.budget_edit_view, name='budget_edit'),
    path('budgets/delete/<int:budget_id>/', views.budget_delete_view, name='budget_delete'),

    # --- Recurring Transactions ---
    path('recurring/', views.recurring_list_view, name='recurring_list'),
    path('recurring/add/', views.recurring_add_view, name='recurring_add'),
    path('recurring/edit/<int:recurring_id>/', views.recurring_edit_view, name='recurring_edit'),
    path('recurring/delete/<int:recurring_id>/', views.recurring_delete_view, name='recurring_delete'),
    path('recurring/toggle/<int:recurring_id>/', views.recurring_toggle_view, name='recurring_toggle'),

    # --- Financial Goals ---
    path('goals/', views.goals_list_view, name='goals_list'),
    path('goals/add/', views.goal_add_view, name='goal_add'),
    path('goals/edit/<int:goal_id>/', views.goal_edit_view, name='goal_edit'),
    path('goals/delete/<int:goal_id>/', views.goal_delete_view, name='goal_delete'),
    path('goals/<int:goal_id>/contribute/', views.goal_contribute_view, name='goal_contribute'),

    # --- CSV Export / Import ---
    path('export/csv/', views.csv_export_view, name='csv_export'),
    path('import/csv/', views.csv_import_view, name='csv_import'),
    path('import-export/', views.csv_import_view, name='import_export'),

    # --- Profile ---
    path('profile/', views.profile_view, name='profile'),
    path('profile/change-password/', views.change_password_view, name='change_password'),

    # --- API Endpoints ---
    path('api/forecast/', views.forecast_view, name='api_forecast'),
]
