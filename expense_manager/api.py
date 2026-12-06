import frappe
from frappe.query_builder.functions import Sum
from expense_manager.expense_manager.doctype.expense.expense import (
    allowed_categories_for,
    create_expense,
    get_blocked_categories,
    get_month_spend,
)
from expense_manager.expense_manager.doctype.dependent.dependent import get_pocket_money_balance
from expense_manager.permissions import get_family
from expense_manager.telegram import LINK_CODE_TTL, create_link_code, get_bot_username

from frappe.utils import (
    add_days,
    add_months,
    cint,
    get_first_day,
    get_first_day_of_week,
    get_fullname,
    get_last_day,
    getdate,
    sbool,
)


def get_period_range(period, date):
    if period == "week":
        start = get_first_day_of_week(date)
        return start, add_days(start, 6)
    return get_first_day(date), get_last_day(date)


@frappe.whitelist()
def get_expense_report(period="month", date=None):
    start, end = get_period_range(period, getdate(date))
    
    expense = frappe.qb.DocType("Expense")
    return (
        frappe.qb.from_(expense)
        .select(expense.spent_by, expense.category, Sum(expense.amount).as_("total"))
        .where(expense.spent_by.isin(get_family(frappe.session.user)))
        .where(expense.expense_date.between(start, end))
        .groupby(expense.spent_by, expense.category)
    ).run(as_dict=True)



@frappe.whitelist()
def get_profile():
    user = frappe.session.user
    return {
        "user": user,
        "full_name": get_fullname(user),
        "dependent": frappe.db.get_value("Dependent", {"user": user}, "name"),
    }


@frappe.whitelist()
def add_dependent(full_name, email, password):
    frappe.only_for("Individual")
    user = frappe.get_doc(
        {
            "doctype": "User",
            "email": email,
            "first_name": full_name,
            "new_password": password,
            "send_welcome_email": 0,
        }
    ).insert(ignore_permissions=True)
    user.add_roles("Dependent")
    return frappe.get_doc(
        {
            "doctype": "Dependent",
            "dependent_name": full_name,
            "user": user.name,
            "parent_user": frappe.session.user,
        }
    ).insert().name

@frappe.whitelist()
def get_budget_status(date=None):
    date = getdate(date)
    user = frappe.session.user
    budgets = frappe.get_list(
        "Budget",
        filters={"user": user, "month": str(date.month), "year": date.year},
        fields=["name", "category", "amount"],
    )
    family = get_family(user)
    return [{**budget, "spent": get_month_spend(family, date, budget.category)} for budget in budgets]


@frappe.whitelist()
def set_budget(category, amount):
    date = getdate()
    filters = {
        "user": frappe.session.user,
        "category": category,
        "month": str(date.month),
        "year": date.year,
    }
    name = frappe.db.exists("Budget", filters)
    budget = frappe.get_doc("Budget", name) if name else frappe.new_doc("Budget")
    budget.update({**filters, "amount": amount})
    budget.save()
    return budget.name


@frappe.whitelist()
def get_dependents():
    dependents = frappe.get_list(
        "Dependent",
        filters={"parent_user": frappe.session.user},
        fields=["name", "dependent_name", "user"],
    )
    return [
        {
            **dependent,
            **get_pocket_money_balance(dependent.name),
            "blocked": get_blocked_categories(dependent.user),
        }
        for dependent in dependents
    ]


@frappe.whitelist(methods=["POST"])
def set_pocket_money(dependent, amount):
    # Only Individual users (parents) can allocate pocket money.
    frappe.only_for("Individual")

    # Fetch the dependent record.
    dependent_doc = frappe.get_doc("Dependent", dependent)

    # Ensure this dependent belongs to the logged-in parent.
    if dependent_doc.parent_user != frappe.session.user:
        frappe.throw(
            "You can only allocate pocket money to your own dependents.",
            frappe.PermissionError,
        )

    # Validate the amount.
    amount = frappe.utils.flt(amount)

    if amount < 0:
        frappe.throw("Pocket money cannot be negative.")

    # Get current month and year.
    date = frappe.utils.getdate()

    filters = {
        "dependent": dependent,
        "month": str(date.month),
        "year": date.year,
    }

    # Find existing monthly allocation.
    name = frappe.db.exists("Pocket Money Allocation", filters)

    allocation = (
        frappe.get_doc("Pocket Money Allocation", name)
        if name
        else frappe.new_doc("Pocket Money Allocation")
    )

    allocation.update({
        **filters,
        "amount": amount,
    })

    allocation.save(ignore_permissions=True)

    return allocation.name

@frappe.whitelist()
def add_expense(category, amount, description=None):
    return create_expense(frappe.session.user, category, amount, description, "Manual").name


@frappe.whitelist()
def get_allowed_categories():
    return allowed_categories_for(frappe.session.user)


@frappe.whitelist()
def set_category_enabled(category, enabled):
    doc = frappe.get_doc("Expense Category", category)
    doc.enabled = 1 if sbool(enabled) else 0
    doc.save()
    return doc.enabled


@frappe.whitelist()
def set_dependent_categories(dependent, blocked):
    frappe.has_permission("Dependent", "write", doc=dependent, throw=True)
    doc = frappe.get_doc("Dependent", dependent)
    doc.set("blocked_categories", [{"category": name} for name in frappe.parse_json(blocked)])
    doc.save()
    return doc.name


@frappe.whitelist()
def get_monthly_trend(months=6):
    today = getdate()
    trend = []
    for offset in range(cint(months) - 1, -1, -1):
        date = add_months(today, -offset)
        rows = get_expense_report("month", date)
        trend.append({"month": date.strftime("%b %Y"), "total": sum(row["total"] for row in rows)})
    return trend


@frappe.whitelist()
def get_telegram_status():
    chat_id = frappe.db.get_value("User", frappe.session.user, "telegram_chat_id")
    return {"linked": bool(chat_id), "bot": get_bot_username()}


@frappe.whitelist()
def generate_link_code():
    return {"code": create_link_code(frappe.session.user), "expires_in": LINK_CODE_TTL}


@frappe.whitelist()
def unlink_telegram():
    frappe.db.set_value("User", frappe.session.user, "telegram_chat_id", None)
