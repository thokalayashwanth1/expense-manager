import frappe
from frappe.model.document import Document


class ExpenseManagerSettings(Document):
	def on_update(self):
		frappe.cache().delete_value("telegram_bot_username")
