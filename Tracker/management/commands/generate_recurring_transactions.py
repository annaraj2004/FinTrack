"""
Management command: generate_recurring_transactions
====================================================

Usage:
    python manage.py generate_recurring_transactions

Finds all active RecurringTransaction objects, generates Expense records
for any missed due dates up to and including today, then advances
next_due_date to the next future date.

Duplicate protection: an Expense is only created if no existing Expense
with the same (user, title, date, amount) already exists.
"""

from datetime import date, timedelta
from dateutil.relativedelta import relativedelta

from django.core.management.base import BaseCommand
from django.db import transaction

from Tracker.models import Expense, RecurringTransaction


class Command(BaseCommand):
    help = 'Generate Expense records for all due recurring transactions.'

    def handle(self, *args, **options):
        today = date.today()
        created_count = 0
        skipped_count = 0

        active_recurring = RecurringTransaction.objects.filter(is_active=True).select_related('user')

        self.stdout.write(f"Processing {active_recurring.count()} active recurring transaction(s)…")

        for rt in active_recurring:
            try:
                with transaction.atomic():
                    # Loop until next_due_date is in the future
                    while rt.next_due_date <= today:
                        due = rt.next_due_date

                        # Respect end_date
                        if rt.end_date is not None and due > rt.end_date:
                            # Deactivate and stop
                            rt.is_active = False
                            rt.save(update_fields=['is_active'])
                            self.stdout.write(
                                self.style.WARNING(
                                    f"  [{rt.title}] Past end_date – deactivated."
                                )
                            )
                            break

                        # Duplicate check
                        already_exists = Expense.objects.filter(
                            user=rt.user,
                            title=rt.title,
                            date=due,
                            amount=rt.amount,
                        ).exists()

                        if already_exists:
                            skipped_count += 1
                            self.stdout.write(
                                f"  [{rt.title}] Duplicate on {due} – skipped."
                            )
                        else:
                            Expense.objects.create(
                                user=rt.user,
                                title=rt.title,
                                amount=rt.amount,
                                transaction_type=rt.transaction_type,
                                category=rt.category,
                                description=(
                                    f"Auto-generated from recurring transaction: {rt.title}"
                                    + (f"\n{rt.description}" if rt.description else "")
                                ),
                                date=due,
                            )
                            created_count += 1
                            self.stdout.write(
                                self.style.SUCCESS(
                                    f"  [{rt.title}] Created expense for {due}."
                                )
                            )

                        # Advance next_due_date by one frequency period
                        rt.next_due_date = self._advance_date(rt.next_due_date, rt.frequency)
                        rt.save(update_fields=['next_due_date'])

            except Exception as exc:  # noqa: BLE001
                self.stderr.write(
                    self.style.ERROR(
                        f"  Error processing '{rt.title}' (id={rt.pk}): {exc}"
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"\nDone. Created: {created_count}, Skipped (duplicates): {skipped_count}."
            )
        )

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _advance_date(current_date, frequency):
        """Return current_date advanced by exactly one frequency period."""
        if frequency == 'daily':
            return current_date + timedelta(days=1)
        elif frequency == 'weekly':
            return current_date + timedelta(weeks=1)
        elif frequency == 'monthly':
            return current_date + relativedelta(months=1)
        elif frequency == 'yearly':
            return current_date + relativedelta(years=1)
        else:
            # Fallback: advance by one month
            return current_date + relativedelta(months=1)
