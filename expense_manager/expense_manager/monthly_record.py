import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, cstr


class MonthlyRecord(Document):
	unique_fields = ("dependent",)

	def validate_period(self):
		if cint(self.month) not in range(1, 13):
			frappe.throw(_("Please select a valid month."))

		if cint(self.year) <= 0:
			frappe.throw(_("Please enter a valid year."))

	def validate_unique_period(self):
		filters = {
			**{field: self.get(field) for field in self.unique_fields},
			"month": cstr(self.month),
			"year": cint(self.year),
			"name": ["!=", self.name],
		}
		if frappe.db.exists(self.doctype, filters):
			frappe.throw(_("{0} already exists for this month.").format(_(self.doctype)))
