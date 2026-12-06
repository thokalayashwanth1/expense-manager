import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cstr, flt, cint


class SavingsEntry(Document):
    def validate(self):
        # Savings amount must be greater than zero.
        if flt(self.amount) <= 0:
            frappe.throw(
                _("Savings amount must be greater than zero."),
                frappe.ValidationError,
            )

        # Validate month.
        month = cstr(self.month).strip()

        if month not in {str(i) for i in range(1, 13)}:
            frappe.throw(
                _("Please select a valid savings month."),
                frappe.ValidationError,
            )

        # Validate year.
        if cint(self.year) <= 0:
            frappe.throw(
                _("Please enter a valid savings year."),
                frappe.ValidationError,
            )

        # Prevent duplicate savings entries for the same month.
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
