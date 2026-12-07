import frappe
from frappe import _
from frappe.utils import flt

from expense_manager.expense_manager.monthly_record import MonthlyRecord


class SavingsEntry(MonthlyRecord):
	def validate(self):
		if flt(self.amount) <= 0:
			frappe.throw(_("Savings amount must be greater than zero."))

		self.validate_period()
		self.validate_unique_period()
