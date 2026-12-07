import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import add_months, getdate, get_last_day
from unittest.mock import patch

from expense_manager.api import add_dependent
from expense_manager.expense_manager.doctype.dependent.dependent import (
    get_pocket_money_balance,
    roll_over_to_savings,
)
from expense_manager.expense_manager.doctype.expense.expense import create_expense
from expense_manager.expense_manager.factories import PASSWORD, make_category, make_dependent, make_user

from expense_manager.expense_manager.doctype.dependent.dependent import (
    get_pocket_money_balance,
    roll_over_all,
    roll_over_to_savings,
)

class TestDependent(FrappeTestCase):
    def setUp(self):
        self.guardian = make_user("test.guardian@example.com", "Individual")
        self.child = "test.child@example.com"
        self.dependent = make_dependent(self.child, self.guardian)
        self.food = make_category("Test Food")
        today = getdate()
        frappe.get_doc(
            {
                "doctype": "Pocket Money Allocation",
                "dependent": self.dependent,
                "month": str(today.month),
                "year": today.year,
                "amount": 1000,
            }
        ).insert()

    def tearDown(self):
        frappe.set_user("Administrator")
        frappe.db.rollback()


    def _roll_over_at_month_end(self, dependent):
        real_getdate = getdate
        month_end = getdate(get_last_day(getdate()))

        def mocked_getdate(value=None):
            if value is None:
                return month_end
            return real_getdate(value)

        with patch(
            "expense_manager.expense_manager.doctype.dependent.dependent.getdate",
            side_effect=mocked_getdate,
        ):
            return roll_over_to_savings(dependent)

    def test_manual_rollover_rejects_before_month_end(self):
        real_getdate = getdate
        middle_of_month = getdate().replace(day=15)

        def mocked_getdate(value=None):
            if value is None:
                return middle_of_month
            return real_getdate(value)

        with patch(
            "expense_manager.expense_manager.doctype.dependent.dependent.getdate",
            side_effect=mocked_getdate,
        ):
            with self.assertRaises(frappe.PermissionError):
                roll_over_to_savings(self.dependent)

    def test_balance_is_allocation_minus_spend(self):
        create_expense(self.child, self.food, 250, "snacks", "Manual")
        balance = get_pocket_money_balance(self.dependent)
        self.assertEqual(balance["allocated"], 1000)
        self.assertEqual(balance["spent"], 250)
        self.assertEqual(balance["balance"], 750)

    def test_rollover_moves_the_balance_once(self):
        create_expense(self.child, self.food, 250, "snacks", "Manual")
        self.assertEqual(self._roll_over_at_month_end(self.dependent), 750)
        self.assertEqual(self._roll_over_at_month_end(self.dependent), 0)
        balance = get_pocket_money_balance(self.dependent)
        self.assertEqual(balance["balance"], 0)
        self.assertEqual(balance["total_savings"], 750)

    def test_overspent_dependent_rolls_over_nothing(self):
        create_expense(self.child, self.food, 1200, "big", "Manual")
        self.assertEqual(self._roll_over_at_month_end(self.dependent), 0)
        self.assertEqual(frappe.get_all("Savings Entry", filters={"dependent": self.dependent}), [])

    def test_dependent_cannot_read_another_dependents_data(self):
        sibling = "test.sibling@example.com"
        other = make_dependent(sibling, self.guardian)
        create_expense(self.child, self.food, 100, "mine", "Manual")
        create_expense(sibling, self.food, 200, "theirs", "Manual")
        frappe.set_user(self.child)
        self.assertEqual(set(frappe.get_list("Expense", pluck="spent_by")), {self.child})
        with self.assertRaises(frappe.PermissionError):
            get_pocket_money_balance(other)

    def test_individual_sees_their_dependents_expenses(self):
        create_expense(self.child, self.food, 100, "kid", "Manual")
        frappe.set_user(self.guardian)
        self.assertIn(self.child, frappe.get_list("Expense", pluck="spent_by"))

    def test_individual_can_add_a_dependent(self):
        frappe.set_user(self.guardian)
        add_dependent("Test Kid Two", "test.kidtwo@example.com", PASSWORD)
        self.assertTrue(
            frappe.db.exists("Dependent", {"user": "test.kidtwo@example.com", "parent_user": self.guardian})
        )
        self.assertIn("Dependent", frappe.get_roles("test.kidtwo@example.com"))

    def test_rollover_rejects_another_month(self):
        previous_month = add_months(getdate(), -1)

        with self.assertRaises(frappe.PermissionError):
            roll_over_to_savings(self.dependent, previous_month)

    def test_rollover_updates_existing_savings_entry(self):
        create_expense(self.child, self.food, 250, "snacks", "Manual")

        self.assertEqual(self._roll_over_at_month_end(self.dependent), 750)

        allocation = frappe.db.get_value(
            "Pocket Money Allocation",
            {"dependent": self.dependent},
            "name",
        )
        frappe.db.set_value(
            "Pocket Money Allocation", allocation, "amount", 1200
        )

        self.assertEqual(self._roll_over_at_month_end(self.dependent), 200)

        entries = frappe.get_all(
            "Savings Entry",
            filters={"dependent": self.dependent},
            fields=["amount"],
        )

        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].amount, 950)

    def test_automatic_rollover_saves_previous_month_balance(self):
        previous_month = add_months(getdate(), -1)

        frappe.get_doc({
            "doctype": "Pocket Money Allocation",
            "dependent": self.dependent,
            "month": str(previous_month.month),
            "year": previous_month.year,
            "amount": 500,
        }).insert()

        roll_over_all()

        filters = {
            "dependent": self.dependent,
            "month": str(previous_month.month),
            "year": previous_month.year,
        }

        entries = frappe.get_all(
            "Savings Entry",
            filters=filters,
            fields=["amount"],
        )

        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].amount, 500)

        roll_over_all()

        entries = frappe.get_all(
            "Savings Entry",
            filters=filters,
            fields=["amount"],
        )

        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0].amount, 500)

    def test_individual_cannot_claim_another_individual_as_a_dependent(self):
        other = make_user("test.other@example.com", "Individual")
        claim = {"doctype": "Dependent", "dependent_name": "x", "user": other, "parent_user": self.guardian}
        frappe.set_user(self.guardian)
        with self.assertRaises(frappe.ValidationError):
            frappe.get_doc(claim).insert()

    def test_individual_cannot_add_a_dependent_under_another_parent(self):
        other_parent = make_user("test.otherparent@example.com", "Individual")
        free_child = make_user("test.freechild@example.com", "Dependent")
        claim = {"doctype": "Dependent", "dependent_name": "x", "user": free_child, "parent_user": other_parent}
        frappe.set_user(self.guardian)
        with self.assertRaises(frappe.PermissionError):
            frappe.get_doc(claim).insert()

    def test_a_user_cannot_be_a_dependent_twice(self):
        other_parent = make_user("test.otherparent@example.com", "Individual")
        claim = {"doctype": "Dependent", "dependent_name": "x", "user": self.child, "parent_user": other_parent}
        with self.assertRaises(frappe.DuplicateEntryError):
            frappe.get_doc(claim).insert()

    def test_a_dependent_cannot_be_moved_to_another_parent(self):
        other_parent = make_user("test.otherparent@example.com", "Individual")
        doc = frappe.get_doc("Dependent", self.dependent)
        doc.parent_user = other_parent
        with self.assertRaises(frappe.CannotChangeConstantError):
            doc.save()
