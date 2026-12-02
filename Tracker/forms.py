"""
Forms for the Expense Tracker Application
==========================================

Django forms handle:
1. Rendering HTML form fields
2. Receiving and cleaning user input
3. Validating data before saving to the database

Forms:
1. UserRegistrationForm – for creating a new account
2. UserLoginForm       – for logging in
3. ExpenseForm         – for adding/editing transactions
4. BudgetForm          – for creating/editing budgets
5. RecurringTransactionForm – for recurring transactions
6. FinancialGoalForm   – for financial goals
7. GoalContributionForm – for goal contributions
8. CSVImportForm       – for CSV file upload
9. ProfileUpdateForm   – for updating user profile
"""

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm
from .models import Expense, Budget, RecurringTransaction, FinancialGoal, GoalContribution


class UserRegistrationForm(forms.ModelForm):
    """
    Form for new user registration.

    We extend ModelForm with 'User' as the model so Django automatically
    creates form fields for 'username', 'email', 'first_name', 'last_name'.
    We manually add 'password' and 'confirm_password' fields.
    """

    # Password fields – use PasswordInput widget to mask the text
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter password (min 8 characters)',
            'id': 'id_password',
        }),
        min_length=8,
        label='Password',
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Confirm your password',
            'id': 'id_confirm_password',
        }),
        label='Confirm Password',
    )

    class Meta:
        model = User
        # Only include these fields from the User model
        fields = ['username', 'first_name', 'last_name', 'email']
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'Choose a username'}),
            'first_name': forms.TextInput(attrs={'placeholder': 'First name'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last name'}),
            'email': forms.EmailInput(attrs={'placeholder': 'Email address'}),
        }

    def clean_email(self):
        """
        Custom validation for email.
        Checks that the email is not already registered by another user.
        """
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email address is already registered.")
        return email

    def clean(self):
        """
        Cross-field validation: ensure password and confirm_password match.
        'clean()' runs after individual field validation.
        """
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        confirm_password = cleaned_data.get('confirm_password')

        if password and confirm_password:
            if password != confirm_password:
                # Attach the error to the confirm_password field
                raise forms.ValidationError({
                    'confirm_password': 'Passwords do not match. Please try again.'
                })

        return cleaned_data

    def save(self, commit=True):
        """
        Override save() to hash the password before saving.
        NEVER store plain text passwords – Django's set_password() hashes it.
        """
        user = super().save(commit=False)
        # set_password hashes the password using Django's PBKDF2 algorithm
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    """
    Form for user login.

    We extend Django's built-in AuthenticationForm which already handles:
    - 'username' and 'password' fields
    - Authentication against the database
    - Invalid credentials error messages
    
    We just customize the widget attributes for styling.
    """

    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'placeholder': 'Enter your username',
            'autofocus': True,
        }),
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Enter your password',
        }),
    )


class ExpenseForm(forms.ModelForm):
    """
    Form for adding and editing transactions.

    Maps to the Expense model. All fields come from the model,
    but we customize widgets for a better user experience.
    Includes receipt file upload support.
    """

    class Meta:
        model = Expense
        # Include these fields (exclude 'user' and 'created_at' – handled in the view)
        fields = ['title', 'amount', 'transaction_type', 'category', 'description', 'date', 'receipt']
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'e.g., Monthly Salary, Grocery Shopping',
            }),
            'amount': forms.NumberInput(attrs={
                'placeholder': '0.00',
                'min': '0.01',
                'step': '0.01',
            }),
            'transaction_type': forms.Select(attrs={
                'id': 'id_transaction_type',
            }),
            'category': forms.Select(attrs={
                'id': 'id_category',
            }),
            'description': forms.Textarea(attrs={
                'placeholder': 'Optional: Add more details about this transaction...',
                'rows': 3,
            }),
            'date': forms.DateInput(attrs={
                'type': 'date',  # HTML5 date picker
            }),
            'receipt': forms.ClearableFileInput(attrs={
                'accept': 'image/*,application/pdf',
            }),
        }

    def clean_amount(self):
        """
        Validate that the amount is a positive number.
        Called automatically by Django during form validation.
        """
        amount = self.cleaned_data.get('amount')
        if amount is not None and amount <= 0:
            raise forms.ValidationError("Amount must be greater than zero.")
        return amount


# ==============================================================
# BUDGET FORMS
# ==============================================================

class BudgetForm(forms.ModelForm):
    """
    Form for creating and editing Budget entries.
    Allows users to set a spending limit for a category in a given month/year.
    """

    class Meta:
        model = Budget
        fields = ['category', 'amount', 'month', 'year']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-select'}),
            'amount': forms.NumberInput(attrs={
                'placeholder': '0.00',
                'min': '0.01',
                'step': '0.01',
                'class': 'form-control',
            }),
            'month': forms.Select(
                choices=[(i, f'{i:02d}') for i in range(1, 13)],
                attrs={'class': 'form-select'},
            ),
            'year': forms.NumberInput(attrs={
                'min': '2000',
                'max': '2100',
                'class': 'form-control',
            }),
        }

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is not None and amount <= 0:
            raise forms.ValidationError("Budget amount must be greater than zero.")
        return amount

    def clean_month(self):
        month = self.cleaned_data.get('month')
        if month is not None and not (1 <= month <= 12):
            raise forms.ValidationError("Month must be between 1 and 12.")
        return month


# ==============================================================
# RECURRING TRANSACTION FORMS
# ==============================================================

class RecurringTransactionForm(forms.ModelForm):
    """
    Form for creating and editing RecurringTransaction entries.
    """

    class Meta:
        model = RecurringTransaction
        fields = [
            'title', 'amount', 'transaction_type', 'category',
            'description', 'frequency', 'start_date', 'next_due_date', 'end_date',
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'e.g., Netflix Subscription, Monthly Rent',
                'class': 'form-control',
            }),
            'amount': forms.NumberInput(attrs={
                'placeholder': '0.00',
                'min': '0.01',
                'step': '0.01',
                'class': 'form-control',
            }),
            'transaction_type': forms.Select(attrs={'class': 'form-select'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={
                'placeholder': 'Optional description...',
                'rows': 3,
                'class': 'form-control',
            }),
            'frequency': forms.Select(attrs={'class': 'form-select'}),
            'start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'next_due_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is not None and amount <= 0:
            raise forms.ValidationError("Amount must be greater than zero.")
        return amount


# ==============================================================
# FINANCIAL GOAL FORMS
# ==============================================================

class FinancialGoalForm(forms.ModelForm):
    """
    Form for creating and editing FinancialGoal entries.
    """

    class Meta:
        model = FinancialGoal
        fields = ['title', 'target_amount', 'target_date', 'status']
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'e.g., Emergency Fund, Vacation Savings',
                'class': 'form-control',
            }),
            'target_amount': forms.NumberInput(attrs={
                'placeholder': '0.00',
                'min': '0.01',
                'step': '0.01',
                'class': 'form-control',
            }),
            'target_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_target_amount(self):
        amount = self.cleaned_data.get('target_amount')
        if amount is not None and amount <= 0:
            raise forms.ValidationError("Target amount must be greater than zero.")
        return amount


# ==============================================================
# GOAL CONTRIBUTION FORMS
# ==============================================================

class GoalContributionForm(forms.ModelForm):
    """
    Form for recording a contribution toward a FinancialGoal.
    """

    class Meta:
        model = GoalContribution
        fields = ['amount', 'contribution_date', 'note']
        widgets = {
            'amount': forms.NumberInput(attrs={
                'placeholder': '0.00',
                'min': '0.01',
                'step': '0.01',
                'class': 'form-control',
            }),
            'contribution_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'note': forms.Textarea(attrs={
                'placeholder': 'Optional note about this contribution...',
                'rows': 2,
                'class': 'form-control',
            }),
        }

    def clean_amount(self):
        amount = self.cleaned_data.get('amount')
        if amount is not None and amount <= 0:
            raise forms.ValidationError("Contribution amount must be greater than zero.")
        return amount


# ==============================================================
# CSV IMPORT FORM
# ==============================================================

class CSVImportForm(forms.Form):
    """
    Simple form with a single file upload field for CSV import.
    """
    csv_file = forms.FileField(
        label='Select CSV File',
        help_text='Upload a CSV file with columns: title, amount, transaction_type, category, date, description',
        widget=forms.ClearableFileInput(attrs={
            'accept': '.csv',
            'class': 'form-control',
        }),
    )

    def clean_csv_file(self):
        csv_file = self.cleaned_data.get('csv_file')
        if csv_file:
            if not csv_file.name.endswith('.csv'):
                raise forms.ValidationError("Only CSV files are allowed.")
            if csv_file.size > 5 * 1024 * 1024:  # 5MB limit
                raise forms.ValidationError("File size must not exceed 5MB.")
        return csv_file


# ==============================================================
# PROFILE UPDATE FORM
# ==============================================================

class ProfileUpdateForm(forms.ModelForm):
    """
    Form for updating the user's profile information (name and email).
    """

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'placeholder': 'First name',
                'class': 'form-control',
            }),
            'last_name': forms.TextInput(attrs={
                'placeholder': 'Last name',
                'class': 'form-control',
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'Email address',
                'class': 'form-control',
            }),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            # Exclude current user when checking for duplicate emails
            qs = User.objects.filter(email=email)
            if self.instance and self.instance.pk:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise forms.ValidationError("This email address is already in use.")
        return email
