app_name = "expense_manager"
app_title = "Expense Manager"
app_publisher = "yashwanth"
app_description = "Personal expense tracking with budgets, dependents and Telegram voice capture"
app_email = "thokala.yashwanth@korecent.com"
app_license = "mit"

after_install = "expense_manager.patches.set_default_settings.execute"

role_home_page = {
	"Dependent": "expense_manager",
}

website_route_rules = [
	{"from_route": "/expense_manager/<path:app_path>", "to_route": "expense_manager"},
]

permission_query_conditions = {
	"Expense": "expense_manager.permissions.expense_query",
	"Dependent": "expense_manager.permissions.dependent_query",
	"Pocket Money Allocation": "expense_manager.permissions.allocation_query",
	"Savings Entry": "expense_manager.permissions.savings_query",
	"Budget": "expense_manager.permissions.budget_query",
}

has_permission = {
	"Dependent": "expense_manager.permissions.dependent_has_permission",
	"Expense": "expense_manager.permissions.expense_has_permission",
	"Budget": "expense_manager.permissions.budget_has_permission",
	"Pocket Money Allocation": "expense_manager.permissions.allocation_has_permission",
	"Savings Entry": "expense_manager.permissions.savings_has_permission",
}

doc_events = {"Error Log": {"before_insert": "expense_manager.telegram.redact_token"}}

scheduler_events = {"monthly": ["expense_manager.expense_manager.doctype.dependent.dependent.roll_over_all"]}

fixtures = [
	{"doctype": "Role", "filters": [["name", "in", ["Individual", "Dependent"]]]},
	{"doctype": "Custom Field", "filters": [["name", "=", "User-telegram_chat_id"]]},
]
