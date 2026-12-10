import frappe
from frappe import _
from frappe.utils import flt

from expense_manager.expense_manager.monthly_record import MonthlyRecord


class Budget(MonthlyRecord):
	unique_fields = ("user", "category")

	def validate(self):
		if flt(self.amount) <= 0:
			frappe.throw(_("Budget amount must be greater than zero."))

		self.validate_period()
		self.validate_unique_period()
