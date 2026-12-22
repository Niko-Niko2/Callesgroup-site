"""Shared by the browser tests.

Pages come out of tools/build.py with curly quotes and non-breaking spaces (typo()). Importing this file makes every text the tests read
come back with plain ones, so a test can say "I reply in under an hour" the way it is written in src/.

wix_form(context) is a stand-in for Wix's form service: the same three steps and fields as the live form, answered on this machine.
The real form is never loaded and nothing can be submitted. Give it a list, wix_form(context, sent), and Send is answered with a made-up
"received" and what would have gone out is added to the list."""
import json
from playwright.sync_api import Locator, Page


def plain(s):
    return s.replace("\u00a0", " ").replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"') if isinstance(s, str) else s


for cls, names in ((Page, ("inner_text", "text_content")), (Locator, ("inner_text", "text_content"))):
    for name in names:
        setattr(cls, name, (lambda f: lambda self, *a, **k: plain(f(self, *a, **k)))(getattr(cls, name)))
for name in ("all_inner_texts", "all_text_contents"):
    setattr(Locator, name, (lambda f: lambda self, *a, **k: [plain(x) for x in f(self, *a, **k)])(getattr(Locator, name)))

FORM = "8b564ebe-a6cc-4e87-8255-c3ebdfde4c20"
_n = [0]


def _id():
    _n[0] += 1
    return "00000000-0000-4000-8000-%012d" % _n[0]


def _opts(values):
    return [{"label": v, "value": v, "id": _id(), "showLabel": True} for v in values]


def _field(ident, target, required, kind):
    return {"id": _id(), "hidden": False, "identifier": ident, "fieldType": "INPUT", "inputOptions": dict({"target": target, "required": required}, **kind)}


def _checks(target, label, values):
    return _field("CHECKBOX_GROUP", target, True, {"inputType": "ARRAY", "arrayOptions": {
        "validation": {"items": {"itemType": "STRING", "stringOptions": {"enum": values}}}, "componentType": "CHECKBOX_GROUP",
        "checkboxGroupOptions": {"label": label, "options": _opts(values), "showLabel": True}}})


def _radio(target, label, values):
    return _field("RADIO_GROUP", target, False, {"inputType": "STRING", "stringOptions": {
        "validation": {"enum": values}, "componentType": "RADIO_GROUP",
        "radioGroupOptions": {"label": label, "options": _opts(values), "showLabel": True, "numberOfColumns": "TWO"}}})


def _text(target, label, ident, required=False, component="TEXT_INPUT", key="textInputOptions", **more):
    return _field(ident, target, required, {"inputType": "STRING", "stringOptions": {
        "validation": {}, "componentType": component, key: dict({"label": label, "showLabel": True}, **more)}})


def _nav():
    return {"id": _id(), "hidden": False, "identifier": "SUBMIT_BUTTON", "fieldType": "DISPLAY", "displayOptions": {
        "displayFieldType": "PAGE_NAVIGATION", "pageNavigationOptions": {"nextPageText": "Continue", "previousPageText": "Back", "submitText": "Send my request"}}}


def _form():
    steps = (
        ("What can I help with?", [
            _checks("what_do_you_need_v6ue3a", "What do you need?", ["Website", "Logo or branding", "Care plan", "Ads", "Not sure yet"]),
            _radio("budget_range_hhraqh", "What's your budget?", ["Under $1,500", "$1,500 to $2,000", "$2,000 to $3,500", "$3,500+", "Not sure yet"]), _nav()]),
        ("About your business", [
            _radio("business_type", "What kind of business?", ["Contractor or trades", "Restaurant or food", "Salon, beauty or wellness", "Shop or retail", "Professional services", "Something else"]),
            _radio("current_website", "Do you have a website now?", ["Yes, but it needs work", "Yes, and it's fine", "Not yet"]), _nav()]),
        ("Where should I reply?", [
            _text("name_4vjodq", "Name", "CONTACTS_FIRST_NAME", True), _text("phone_eb93js", "Phone", "CONTACTS_PHONE", True, "PHONE_INPUT", "phoneInputOptions", defaultCountryCode="US"),
            _text("business_name_b86a13", "Business name", "CONTACTS_COMPANY"), _text("email_9vqbbv", "Email", "CONTACTS_EMAIL"),
            _text("message_ljc5n1", "Anything else I should know?", "TEXT_AREA"), _nav()]))
    layout = lambda fields: {k: {"items": [{"fieldId": f["id"], "row": i, "column": 0, "width": 12} for i, f in enumerate(fields)]} for k in ("large", "medium", "small")}
    return {"form": {"id": FORM, "name": "Quote", "formFields": [f for _, fs in steps for f in fs], "enabled": True, "submitSettings": {},
                     "steps": [{"id": _id(), "name": name, "hidden": False, "layout": layout(fs)} for name, fs in steps]}}


def wix_form(context, sent=None):
    head = {"access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "*", "content-type": "application/json"}
    form = json.dumps(_form())

    def answer(route):
        url = route.request.url
        if route.request.method == "OPTIONS": return route.fulfill(status=200, headers=head, body="")
        if "oauth2/token" in url: return route.fulfill(status=200, headers=head, body=json.dumps({"access_token": "t", "refresh_token": "r", "expires_in": 14400, "token_type": "Bearer"}))
        if "/v4/forms/" in url: return route.fulfill(status=200, headers=head, body=form)
        if sent is not None and url.endswith("/v4/submissions"):
            sent.append(json.loads(route.request.post_data)["submission"]["submissions"])
            return route.fulfill(status=200, headers=head, body=json.dumps({"submission": {"id": _id(), "status": "CONFIRMED"}}))
        return route.abort()  # a submission would come through here
    context.route("**/www.wixapis.com/**", answer)
