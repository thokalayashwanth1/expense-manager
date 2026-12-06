import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import getdate

from expense_manager.expense_manager.factories import (
    make_category,
    make_user,
)


class TestBudget(FrappeTestCase):
    def setUp(self):
        frappe.set_user("Administrator")

        self.user = make_user(
            "test.budget.owner@example.com",
            "Individual",
        )

        self.category = make_category("Test Budget Category")

        frappe.set_user(self.user)

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()

    def make_budget(self, amount):
        today = getdate()

        return frappe.get_doc({
            "doctype": "Budget",
            "user": self.user,
            "category": self.category,
            "amount": amount,
            "month": str(today.month),
            "year": today.year,
        })

    def test_zero_budget_is_rejected(self):
        with self.assertRaises(frappe.ValidationError):
            self.make_budget(0).insert()

    def test_negative_budget_is_rejected(self):
        with self.assertRaises(frappe.ValidationError):
            self.make_budget(-100).insert()

    def test_positive_budget_is_allowed(self):
        budget = self.make_budget(5000)
        budget.insert()

        self.assertTrue(budget.name)
