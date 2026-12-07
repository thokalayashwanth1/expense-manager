import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, cstr, flt


class SavingsEntry(Document):
	def validate(self):
		if flt(self.amount) <= 0:
			frappe.throw(
				_("Savings amount must be greater than zero."),
				frappe.ValidationError,
			)

		month = cstr(self.month).strip()

		if month not in {str(i) for i in range(1, 13)}:
			frappe.throw(
				_("Please select a valid savings month."),
				frappe.ValidationError,
			)

		if cint(self.year) <= 0:
			frappe.throw(
				_("Please enter a valid savings year."),
				frappe.ValidationError,
			)

		existing = frappe.db.get_value(
			"Savings Entry",
			{
				"dependent": self.dependent,
				"month": month,
				"year": cint(self.year),
			},
			"name",
		)

		if existing and existing != self.name:
			frappe.throw(
				_("A savings entry already exists for this dependent and month."),
				frappe.ValidationError,
			)
