import frappe


def get_family(user):
    dependents = frappe.get_all(
        "Dependent",
        filters={"parent_user": user},
        pluck="user",
    )
    return [user, *dependents]


def expense_query(user):
    if user == "Administrator":
        return ""

    family = ", ".join(
        frappe.db.escape(member)
        for member in get_family(user)
    )

    return f"`tabExpense`.spent_by in ({family})"


def dependent_query(user):
    if user == "Administrator":
        return ""

    return (
        f"(`tabDependent`.user = {frappe.db.escape(user)} "
        f"or `tabDependent`.parent_user = {frappe.db.escape(user)})"
    )


def family_filter(table, column):
    def query(user):
        if user == "Administrator":
            return ""

        dependents = frappe.get_all(
            "Dependent",
            or_filters={
                "user": user,
                "parent_user": user,
            },
            pluck="name",
        )

        names = ", ".join(
            frappe.db.escape(name)
            for name in dependents
        ) or "''"

        return f"`tab{table}`.{column} in ({names})"

    return query


allocation_query = family_filter(
    "Pocket Money Allocation", "dependent"
)

savings_query = family_filter(
    "Savings Entry", "dependent"
)


def budget_query(user):
    if user == "Administrator":
        return ""

    return f"`tabBudget`.user = {frappe.db.escape(user)}"


def dependent_has_permission(doc, user=None, permission_type=None):
    user = user or frappe.session.user

    if user == "Administrator":
        return None

    if permission_type == "read":
        return user in (doc.user, doc.parent_user)

    if permission_type in ("write", "create"):
        return user == doc.parent_user

    if permission_type == "delete":
        return False

    return None


def expense_has_permission(doc, user=None, permission_type=None):
    user = user or frappe.session.user

    if user == "Administrator":
        return None

    if permission_type == "read":
        return doc.spent_by in get_family(user)

    if permission_type in ("write", "delete"):
        if doc.spent_by != user:
            return False

        # Let normal DocType role permissions decide
        # whether this user can edit or delete.
        return None

    return None


def budget_has_permission(doc, user=None, permission_type=None):
    user = user or frappe.session.user

    if user == "Administrator":
        return None

    if permission_type == "create":
        return doc.user == user

    if permission_type in ("read", "write", "delete"):
        if doc.user != user:
            return False

    return None


def allocation_has_permission(doc, user=None, permission_type=None):
    user = user or frappe.session.user

    if user == "Administrator":
        return None

    dependent = frappe.db.get_value(
        "Dependent",
        doc.dependent,
        ["user", "parent_user"],
        as_dict=True,
    )

    if not dependent:
        return False

    if permission_type == "read":
        return user in (dependent.user, dependent.parent_user)

    if permission_type in ("create", "write", "delete"):
        return user == dependent.parent_user

    return None


def savings_has_permission(doc, user=None, permission_type=None):
    user = user or frappe.session.user

    if user == "Administrator":
        return None

    dependent = frappe.db.get_value(
        "Dependent",
        doc.dependent,
        ["user", "parent_user"],
        as_dict=True,
    )

    if not dependent:
        return False

    if permission_type == "read":
        return user in (dependent.user, dependent.parent_user)

    if permission_type in ("create", "write", "delete"):
        return False

    return None
