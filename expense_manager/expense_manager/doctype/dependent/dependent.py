import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import add_months, getdate, get_last_day

from expense_manager.expense_manager.doctype.expense.expense import get_month_spend


class Dependent(Document):
    def validate(self):
        if self.is_new():
            self.validate_ownership()
            return

        previous = self.get_doc_before_save()

        if previous and (
            self.user != previous.user
            or self.parent_user != previous.parent_user
        ):
            frappe.throw(
                _("A dependent's user and parent cannot be changed after creation."),
                frappe.CannotChangeConstantError,
            )

    def validate_ownership(self):
        session_user = frappe.session.user
        if self.parent_user != session_user and "System Manager" not in frappe.get_roles(session_user):
            frappe.throw(_("You can only add your own dependents."), frappe.PermissionError)

        # an existing individual must not be turned into someone's dependent
        roles = frappe.get_roles(self.user)
        if self.user == self.parent_user or "Dependent" not in roles or "Individual" in roles:
            frappe.throw(_("{0} cannot be added as a dependent.").format(self.user))

        if frappe.db.exists("Dependent", {"user": self.user, "name": ["!=", self.name]}):
            frappe.throw(_("{0} is already a dependent.").format(self.user), frappe.DuplicateEntryError)


def get_month_amount(doctype, dependent, date):
    return sum(
        frappe.get_all(
            doctype,
            filters={"dependent": dependent, "month": str(date.month), "year": date.year},
            pluck="amount",
        )
    )


@frappe.whitelist()
def get_pocket_money_balance(dependent, date=None):
    frappe.has_permission("Dependent", doc=dependent, throw=True)
    date = getdate(date)
    user = frappe.db.get_value("Dependent", dependent, "user")
    allocated = get_month_amount("Pocket Money Allocation", dependent, date)
    spent = get_month_spend(user, date)
    saved = get_month_amount("Savings Entry", dependent, date)
    return {
        "allocated": allocated,
        "spent": spent,
        "saved": saved,
        "balance": allocated - spent - saved,
        "total_savings": sum(
            frappe.get_all("Savings Entry", filters={"dependent": dependent}, pluck="amount")
        ),
    }


@frappe.whitelist(methods=["POST"])
def roll_over_to_savings(dependent, date=None):
    date = getdate(date)
    today = getdate()

    if (date.month, date.year) != (today.month, today.year):
        frappe.throw(
            _("You can only roll over the current month's balance."),
            frappe.PermissionError,
        )

    if today != getdate(get_last_day(date)):
        frappe.throw(
            _("You can only roll over unused pocket money on the last day of the month."),
            frappe.PermissionError,
        )

    return _roll_over_to_savings(dependent, date)


def _roll_over_to_savings(dependent, date):
    date = getdate(date)
    balance = get_pocket_money_balance(dependent, date)["balance"]

    if balance <= 0:
        return 0

    filters = {
        "dependent": dependent,
        "month": str(date.month),
        "year": date.year,
    }

    existing_name = frappe.db.get_value(
        "Savings Entry", filters, "name"
    )

    if existing_name:
        savings = frappe.get_doc("Savings Entry", existing_name)
        savings.amount = (savings.amount or 0) + balance
        savings.save(ignore_permissions=True)
    else:
        frappe.get_doc({
            "doctype": "Savings Entry",
            **filters,
            "amount": balance,
        }).insert(ignore_permissions=True)

    return balance


def roll_over_all():
    date = add_months(getdate(), -1)

    for dependent in frappe.get_all("Dependent", pluck="name"):
        _roll_over_to_savings(dependent, date)
