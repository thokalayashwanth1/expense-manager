import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class Budget(Document):
    def validate(self):
        if flt(self.amount) <= 0:
            frappe.throw(
                _("Budget amount must be greater than zero."),
                frappe.ValidationError,
            )
