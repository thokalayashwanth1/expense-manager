import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, cstr, flt


class PocketMoneyAllocation(Document):
    def validate(self):
        # Pocket money cannot be negative.
        if flt(self.amount) < 0:
            frappe.throw(
                _("Pocket money cannot be negative."),
                frappe.ValidationError,
            )

        # Validate month.
        month = cstr(self.month).strip()

        if month not in {str(i) for i in range(1, 13)}:
            frappe.throw(
                _("Please select a valid month."),
                frappe.ValidationError,
            )

        # Validate year.
        if cint(self.year) <= 0:
            frappe.throw(
                _("Please enter a valid year."),
                frappe.ValidationError,
            )

        # Prevent duplicate monthly allocations.
        existing = frappe.db.get_value(
            "Pocket Money Allocation",
            {
                "dependent": self.dependent,
                "month": month,
                "year": cint(self.year),
            },
            "name",
        )

        if existing and existing != self.name:
            frappe.throw(
                _("An allocation already exists for this dependent and month."),
                frappe.ValidationError,
            )
