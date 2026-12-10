import base64
import hmac
import secrets
import time

import frappe
import requests
from frappe.integrations.utils import make_post_request
from frappe.utils import cstr, flt, get_fullname, getdate

from expense_manager.expense_manager.doctype.dependent.dependent import get_pocket_money_balance
from expense_manager.expense_manager.doctype.expense.expense import (
	allowed_categories_for,
	budget_owner,
	create_expense,
	get_budget,
	get_month_spend,
)
from expense_manager.permissions import get_family

LINK_CODE_TTL = 600
GEMINI_ATTEMPTS = 3


def get_settings():
	return frappe.get_single("Expense Manager Settings")


def redact_token(doc, method=None):
	try:
		token = get_settings().get_password("telegram_bot_token", raise_exception=False)
	except Exception:
		return

	if token:
		doc.error = cstr(doc.error).replace(token, "***")
		doc.method = cstr(doc.method).replace(token, "***")


def telegram_url(path, file=False):
	settings = get_settings()
	prefix = "file/bot" if file else "bot"
	base_url = cstr(settings.telegram_api_url).rstrip("/")
	return f"{base_url}/{prefix}{settings.get_password('telegram_bot_token')}/{path}"


def send_message(chat_id, text):
	make_post_request(telegram_url("sendMessage"), json={"chat_id": chat_id, "text": text})


def get_user_by_chat_id(chat_id):
	return frappe.db.get_value("User", {"telegram_chat_id": chat_id})


def is_valid_request():
	secret = get_settings().get_password("webhook_secret", raise_exception=False)
	received = cstr(frappe.get_request_header("X-Telegram-Bot-Api-Secret-Token"))
	return bool(secret) and hmac.compare_digest(secret, received)


def download_voice(file_id):
	file_info = make_post_request(telegram_url("getFile"), json={"file_id": file_id})
	response = requests.get(telegram_url(file_info["result"]["file_path"], file=True), timeout=30)
	response.raise_for_status()
	return response.content


def generate(parts, **body):
	settings = get_settings()
	url = f"{cstr(settings.gemini_api_url).rstrip('/')}/{settings.gemini_model}:generateContent"
	headers = {"x-goog-api-key": settings.get_password("gemini_api_key")}
	payload = {"contents": [{"parts": parts}], **body}
	for attempt in range(1, GEMINI_ATTEMPTS + 1):
		try:
			response = make_post_request(url, headers=headers, json=payload)
			break
		except requests.exceptions.RequestException as error:
			status = getattr(error.response, "status_code", None)
			if attempt == GEMINI_ATTEMPTS or status not in (None, 429, 500, 503):
				raise
			time.sleep(attempt)
	return cstr(response["candidates"][0]["content"]["parts"][0]["text"]).strip()


def transcribe(audio):
	return generate(
		[
			{"text": get_settings().transcription_prompt},
			{"inline_data": {"mime_type": "audio/ogg", "data": base64.b64encode(audio).decode()}},
		]
	)


def extract_expense(text, categories, people):
	prompt = frappe.render_template(
		get_settings().extraction_prompt,
		{
			"categories": frappe.as_json(categories, indent=None),
			"people": frappe.as_json(people, indent=None),
		},
	)
	return frappe.parse_json(
		generate(
			[{"text": text}],
			system_instruction={"parts": [{"text": prompt}]},
			generationConfig={"responseMimeType": "application/json"},
		)
	)


def get_family_members(user):
	members = frappe.get_all("Dependent", filters={"parent_user": user}, fields=["dependent_name", "user"])
	return {member.dependent_name: member.user for member in members}


def format_amount(value):
	return f"{flt(value, 2):,.2f}".removesuffix(".00")


def build_summary(expense):
	date = getdate(expense.expense_date)
	summary = f"Recorded {format_amount(expense.amount)} under {expense.category} for {get_fullname(expense.spent_by)}."

	owner = budget_owner(expense.spent_by)
	budget = get_budget(owner, expense.category, date)

	if budget:
		spent = get_month_spend(get_family(owner), date, expense.category)
		summary += (
			f" {expense.category} budget: {format_amount(spent)} of {format_amount(budget)} used this month."
		)

	dependent = frappe.db.get_value("Dependent", {"user": expense.spent_by})
	if dependent:
		summary += f" Pocket money left: {format_amount(get_pocket_money_balance(dependent)['balance'])}."

	return summary


def handle_voice(chat_id, user, voice):
	text = transcribe(download_voice(voice["file_id"]))
	members = get_family_members(user)
	expense = extract_expense(text, allowed_categories_for(user), list(members))
	amount = flt(expense.get("amount"))
	if amount <= 0 or not expense.get("category"):
		return send_message(chat_id, f'I heard "{text}" but could not find an amount and category.')

	payer = members.get(expense.get("person"), user)
	if expense["category"] not in allowed_categories_for(payer):
		return send_message(chat_id, f"{expense['category']} is not available for {get_fullname(payer)}.")

	doc = create_expense(payer, expense["category"], amount, expense.get("description"), "Telegram")
	send_message(chat_id, build_summary(doc))


@frappe.whitelist(allow_guest=True)
def webhook():
	if not is_valid_request():
		frappe.throw("Invalid secret", frappe.PermissionError)

	frappe.enqueue(process_update, update=frappe.parse_json(cstr(frappe.request.data)), queue="short")


def link_code_key(code):
	return f"telegram_link:{code}"


def create_link_code(user):
	code = f"{secrets.randbelow(10**6):06d}"
	frappe.cache().set_value(link_code_key(code), user, expires_in_sec=LINK_CODE_TTL)
	return code


def fetch_bot_username():
	if not get_settings().get_password("telegram_bot_token", raise_exception=False):
		return None
	return make_post_request(telegram_url("getMe"))["result"]["username"]


def get_bot_username():
	return frappe.cache().get_value("telegram_bot_username", generator=fetch_bot_username)


def link_account(chat_id, code):
	user = frappe.cache().get_value(link_code_key(code))
	if not user:
		return send_message(
			chat_id, "That code is invalid or has expired. Generate a new one on the Telegram page."
		)

	frappe.cache().delete_value(link_code_key(code))
	frappe.db.set_value("User", {"telegram_chat_id": chat_id}, "telegram_chat_id", None)
	frappe.db.set_value("User", user, "telegram_chat_id", chat_id)
	send_message(chat_id, f"Linked to {get_fullname(user)}. Send me a voice note describing an expense.")


def process_update(update):
	message = update.get("message") or {}
	chat_id = cstr(message.get("chat", {}).get("id"))
	if not chat_id:
		return

	command, _, argument = cstr(message.get("text")).partition(" ")
	if command in ("/link", "/start") and argument.strip():
		return link_account(chat_id, argument.strip())

	user = get_user_by_chat_id(chat_id)
	if not user:
		return send_message(
			chat_id,
			"This chat is not linked yet. Open the Telegram page in the app, "
			"generate a code and send it here as /link CODE.",
		)

	frappe.set_user(user)
	if "voice" in message:
		try:
			return handle_voice(chat_id, user, message["voice"])
		except Exception:
			frappe.log_error()
			return send_message(chat_id, "Could not process that voice note.")
	send_message(chat_id, "Send me a voice note describing your expense.")
