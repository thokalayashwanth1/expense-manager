import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import getdate

from expense_manager.expense_manager.factories import (
    make_dependent,
    make_user,
)


class TestSavingsEntry(FrappeTestCase):

    def setUp(self):
        frappe.set_user("Administrator")

        self.guardian = make_user(
            "test.savings.guardian@example.com",
            "Individual",
        )

        self.child = "test.savings.child@example.com"

        self.dependent = make_dependent(
            self.child,
            self.guardian,
        )

        today = getdate()
        self.month = str(today.month)
        self.year = today.year

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def make_savings(self, amount, month=None, year=None):
        return frappe.get_doc({
            "doctype": "Savings Entry",
            "dependent": self.dependent,
            "amount": amount,
            "month": month if month is not None else self.month,
            "year": year if year is not None else self.year,
        })

    def test_positive_savings_is_allowed(self):
        savings = self.make_savings(500)
        savings.insert(ignore_permissions=True)

        self.assertTrue(savings.name)

    def test_zero_savings_is_rejected(self):
        with self.assertRaises(frappe.ValidationError):
            self.make_savings(0).insert(ignore_permissions=True)

    def test_negative_savings_is_rejected(self):
        with self.assertRaises(frappe.ValidationError):
            self.make_savings(-100).insert(ignore_permissions=True)

    def test_invalid_month_is_rejected(self):
        with self.assertRaises(frappe.ValidationError):
            self.make_savings(500, month="13").insert(
                ignore_permissions=True
            )

    def test_invalid_year_is_rejected(self):
        with self.assertRaises(frappe.ValidationError):
            self.make_savings(500, year=0).insert(
                ignore_permissions=True
            )

    def test_duplicate_monthly_savings_is_rejected(self):
        self.make_savings(500).insert(ignore_permissions=True)

        with self.assertRaises(frappe.ValidationError):
            self.make_savings(300).insert(ignore_permissions=True)
