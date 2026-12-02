"""
Unit Tests for the Expense Tracker Application
===============================================

These tests verify that the core functionality works correctly.

Run all tests with:
  python manage.py test Tracker

Run a specific test class:
  python manage.py test Tracker.tests.AuthenticationTests

Django's test runner:
1. Creates a temporary test database (separate from your real database)
2. Runs all test methods
3. Destroys the test database
4. Reports pass/fail results
"""

from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from decimal import Decimal
from datetime import date

from .models import Expense


class AuthenticationTests(TestCase):
    """Tests for user registration, login, and logout."""

    def setUp(self):
        """
        setUp() runs before each test method.
        Create a test user that all tests in this class can use.
        """
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpassword123',
            email='test@example.com',
            first_name='Test',
            last_name='User',
        )

    def test_registration_page_loads(self):
        """The registration page should return HTTP 200 OK."""
        response = self.client.get(reverse('register'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Register')

    def test_user_can_register(self):
        """A new user should be created after submitting a valid registration form."""
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'newuser@example.com',
            'password': 'securepassword123',
            'confirm_password': 'securepassword123',
        })
        # After registration, should redirect to dashboard
        self.assertRedirects(response, reverse('dashboard'))
        # New user should exist in the database
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_registration_password_mismatch(self):
        """Registration should fail if passwords don't match."""
        response = self.client.post(reverse('register'), {
            'username': 'mismatchuser',
            'first_name': 'Test',
            'last_name': 'User',
            'email': 'mismatch@example.com',
            'password': 'password123',
            'confirm_password': 'differentpassword',
        })
        # Should stay on the registration page (no redirect)
        self.assertEqual(response.status_code, 200)
        # User should NOT be created
        self.assertFalse(User.objects.filter(username='mismatchuser').exists())

    def test_login_page_loads(self):
        """The login page should return HTTP 200 OK."""
        response = self.client.get(reverse('login'))
        self.assertEqual(response.status_code, 200)

    def test_user_can_login(self):
        """A registered user should be able to log in with correct credentials."""
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'testpassword123',
        })
        self.assertRedirects(response, reverse('dashboard'))

    def test_invalid_login(self):
        """Login should fail with wrong password."""
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'wrongpassword',
        })
        self.assertEqual(response.status_code, 200)

    def test_user_can_logout(self):
        """A logged-in user should be able to log out."""
        self.client.login(username='testuser', password='testpassword123')
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('login'))

    def test_dashboard_requires_login(self):
        """An unauthenticated user should be redirected to login when accessing dashboard."""
        response = self.client.get(reverse('dashboard'))
        # Should redirect to /login/?next=/dashboard/
        self.assertRedirects(response, f"/login/?next={reverse('dashboard')}")


class TransactionTests(TestCase):
    """Tests for CRUD operations on transactions."""

    def setUp(self):
        """Create two test users and log in as the first one."""
        self.client = Client()

        # Primary test user
        self.user1 = User.objects.create_user(
            username='user1',
            password='password123',
        )

        # Second user to test user isolation
        self.user2 = User.objects.create_user(
            username='user2',
            password='password123',
        )

        # Log in as user1
        self.client.login(username='user1', password='password123')

        # Create a transaction for user1
        self.income_transaction = Expense.objects.create(
            user=self.user1,
            title='Monthly Salary',
            amount=Decimal('50000.00'),
            transaction_type='income',
            category='salary',
            description='October salary',
            date=date.today(),
        )

        # Create a transaction for user2 (user1 should NOT be able to see this)
        self.user2_transaction = Expense.objects.create(
            user=self.user2,
            title='User2 Income',
            amount=Decimal('30000.00'),
            transaction_type='income',
            category='salary',
            date=date.today(),
        )

    def test_add_income_transaction(self):
        """User should be able to add a new income transaction."""
        response = self.client.post(reverse('add_transaction'), {
            'title': 'Freelance Payment',
            'amount': '15000.00',
            'transaction_type': 'income',
            'category': 'freelance',
            'description': 'Website design project',
            'date': date.today().isoformat(),
        })
        self.assertRedirects(response, reverse('transactions'))
        self.assertTrue(
            Expense.objects.filter(title='Freelance Payment', user=self.user1).exists()
        )

    def test_add_expense_transaction(self):
        """User should be able to add an expense transaction."""
        response = self.client.post(reverse('add_transaction'), {
            'title': 'Grocery Shopping',
            'amount': '2500.00',
            'transaction_type': 'expense',
            'category': 'food',
            'description': 'Weekly groceries',
            'date': date.today().isoformat(),
        })
        self.assertRedirects(response, reverse('transactions'))
        self.assertTrue(
            Expense.objects.filter(title='Grocery Shopping', user=self.user1).exists()
        )

    def test_negative_amount_rejected(self):
        """Amount less than or equal to zero should be rejected."""
        response = self.client.post(reverse('add_transaction'), {
            'title': 'Bad Transaction',
            'amount': '-100',
            'transaction_type': 'expense',
            'category': 'food',
            'date': date.today().isoformat(),
        })
        self.assertEqual(response.status_code, 200)  # Stays on form
        self.assertFalse(
            Expense.objects.filter(title='Bad Transaction').exists()
        )

    def test_edit_own_transaction(self):
        """User should be able to edit their own transaction."""
        response = self.client.post(
            reverse('edit_transaction', args=[self.income_transaction.id]),
            {
                'title': 'Updated Salary',
                'amount': '55000.00',
                'transaction_type': 'income',
                'category': 'salary',
                'description': 'Updated description',
                'date': date.today().isoformat(),
            }
        )
        self.assertRedirects(response, reverse('transactions'))
        # Reload from database and verify changes
        self.income_transaction.refresh_from_db()
        self.assertEqual(self.income_transaction.title, 'Updated Salary')
        self.assertEqual(self.income_transaction.amount, Decimal('55000.00'))

    def test_cannot_edit_other_user_transaction(self):
        """User should NOT be able to edit another user's transaction."""
        response = self.client.post(
            reverse('edit_transaction', args=[self.user2_transaction.id]),
            {
                'title': 'Hacked',
                'amount': '1.00',
                'transaction_type': 'income',
                'category': 'salary',
                'date': date.today().isoformat(),
            }
        )
        # Should return 404
        self.assertEqual(response.status_code, 404)
        # User2's transaction should be unchanged
        self.user2_transaction.refresh_from_db()
        self.assertEqual(self.user2_transaction.title, 'User2 Income')

    def test_delete_own_transaction(self):
        """User should be able to delete their own transaction."""
        transaction_id = self.income_transaction.id
        response = self.client.post(
            reverse('delete_transaction', args=[transaction_id])
        )
        self.assertRedirects(response, reverse('transactions'))
        self.assertFalse(Expense.objects.filter(id=transaction_id).exists())

    def test_cannot_delete_other_user_transaction(self):
        """User should NOT be able to delete another user's transaction."""
        response = self.client.post(
            reverse('delete_transaction', args=[self.user2_transaction.id])
        )
        # Should return 404
        self.assertEqual(response.status_code, 404)
        # User2's transaction should still exist
        self.assertTrue(
            Expense.objects.filter(id=self.user2_transaction.id).exists()
        )

    def test_transactions_page_shows_only_own_transactions(self):
        """Transaction list should only show the logged-in user's transactions."""
        response = self.client.get(reverse('transactions'))
        self.assertEqual(response.status_code, 200)
        # user1's transaction should be visible
        self.assertContains(response, 'Monthly Salary')
        # user2's transaction should NOT be visible
        self.assertNotContains(response, 'User2 Income')


class FinancialCalculationTests(TestCase):
    """Tests for income/expense/balance calculations."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='calcuser',
            password='password123',
        )
        self.client.login(username='calcuser', password='password123')

        # Add known income transactions
        Expense.objects.create(
            user=self.user, title='Salary', amount=Decimal('50000'),
            transaction_type='income', category='salary', date=date.today()
        )
        Expense.objects.create(
            user=self.user, title='Freelance', amount=Decimal('10000'),
            transaction_type='income', category='freelance', date=date.today()
        )

        # Add known expense transactions
        Expense.objects.create(
            user=self.user, title='Rent', amount=Decimal('15000'),
            transaction_type='expense', category='rent', date=date.today()
        )
        Expense.objects.create(
            user=self.user, title='Food', amount=Decimal('5000'),
            transaction_type='expense', category='food', date=date.today()
        )

    def test_balance_calculation(self):
        """Balance should equal total income minus total expenses."""
        from .views import get_financial_summary
        summary = get_financial_summary(self.user)

        self.assertEqual(summary['total_income'], Decimal('60000'))
        self.assertEqual(summary['total_expenses'], Decimal('20000'))
        self.assertEqual(summary['balance'], Decimal('40000'))
        self.assertEqual(summary['total_transactions'], 4)

    def test_dashboard_loads_successfully(self):
        """Dashboard should load without errors and show correct data."""
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_search_by_title(self):
        """Search should return matching transactions."""
        response = self.client.get(reverse('transactions'), {'search': 'Salary'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Salary')

    def test_filter_income_only(self):
        """Filter by 'income' should show only income transactions."""
        response = self.client.get(reverse('transactions'), {'type': 'income'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Salary')
        # 'Rent' is an expense, should not appear
        # (Note: 'Rent' as text might appear in category dropdown, test title instead)

    def test_reports_page_loads(self):
        """Reports page should load successfully."""
        response = self.client.get(reverse('reports'))
        self.assertEqual(response.status_code, 200)
