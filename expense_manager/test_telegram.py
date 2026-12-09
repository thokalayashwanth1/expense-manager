import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils.password import set_encrypted_password

TOKEN = "123456:SECRET-TOKEN"


class TestTelegram(FrappeTestCase):
	def test_error_log_masks_the_bot_token(self):
		set_encrypted_password(
			"Expense Manager Settings", "Expense Manager Settings", TOKEN, "telegram_bot_token"
		)
		log = frappe.get_doc(
			doctype="Error Log",
			method=f"POST {TOKEN}",
			error=f"HTTPError for url: https://api.telegram.org/bot{TOKEN}/sendMessage",
		).insert(ignore_permissions=True)

		self.assertNotIn("SECRET-TOKEN", log.error)
		self.assertNotIn("SECRET-TOKEN", log.method)
		self.assertIn("/bot***/sendMessage", log.error)
