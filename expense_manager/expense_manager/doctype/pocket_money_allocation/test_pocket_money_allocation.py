import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import getdate

from expense_manager.expense_manager.factories import (
    make_dependent,
    make_user,
)


class TestPocketMoneyAllocation(FrappeTestCase):

    def setUp(self):
        frappe.set_user("Administrator")

        self.guardian = make_user(
            "test.allowance.guardian@example.com",
            "Individual",
        )

        self.child = "test.allowance.child@example.com"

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

    def make_allocation(self, amount, month=None, year=None):
        return frappe.get_doc({
            "doctype": "Pocket Money Allocation",
            "dependent": self.dependent,
            "amount": amount,
            "month": month if month is not None else self.month,
            "year": year if year is not None else self.year,
        })

    def test_positive_allocation_is_allowed(self):
        allocation = self.make_allocation(1000)
        allocation.insert()

        self.assertTrue(allocation.name)

    def test_zero_allocation_is_allowed(self):
        allocation = self.make_allocation(0)
        allocation.insert()

        self.assertTrue(allocation.name)

    def test_negative_allocation_is_rejected(self):
        with self.assertRaises(frappe.ValidationError):
            self.make_allocation(-100).insert()

    def test_invalid_month_is_rejected(self):
        with self.assertRaises(frappe.ValidationError):
            self.make_allocation(1000, month="13").insert()

    def test_invalid_year_is_rejected(self):
        with self.assertRaises(frappe.ValidationError):
            self.make_allocation(1000, year=0).insert()

    def test_duplicate_monthly_allocation_is_rejected(self):
        self.make_allocation(1000).insert()

        with self.assertRaises(frappe.ValidationError):
            self.make_allocation(1500).insert()

