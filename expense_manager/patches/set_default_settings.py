import frappe

SETTINGS = "Expense Manager Settings"


def execute():
    for field in frappe.get_meta(SETTINGS).fields:
        if field.default and not frappe.db.get_single_value(SETTINGS, field.fieldname):
            frappe.db.set_single_value(SETTINGS, field.fieldname, field.default)
