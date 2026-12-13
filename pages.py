"""GitHub Pages entry point: Python event handling and browser data storage."""
import json
from datetime import date
from pyscript import document, window, when
from backend import PRODUCTS
from gui import render_dashboard

KEY = "styletrack-sales-v1:" + str(window.location.pathname)
records = []
target = 50000
storage_warning = ""
try:
    saved = window.localStorage.getItem(KEY)
    if saved:
        data = json.loads(str(saved))
        records = data["records"]
        target = int(data["target"])
except Exception:
    storage_warning = "Browser storage is unavailable or unreadable. Records may not survive a reload."


def save():
    global storage_warning
    try:
        window.localStorage.setItem(KEY, json.dumps({"records": records, "target": target}))
    except Exception:
        storage_warning = "Could not save to browser storage. Records will remain for this session only."


def refresh(error=""):
    """Reuse the existing Python HTML renderer and dark-blue CSS."""
    message = " ".join(x for x in (error, storage_warning) if x)
    html = render_dashboard(records, target, message)
    fragment = html.split("<body>", 1)[1].rsplit("</body>", 1)[0]
    document.getElementById("dashboard").innerHTML = fragment


@when("submit", "#dashboard")
def handle_submit(event):
    """Handle HTML form events in Python, without sending a server request."""
    global target
    event.preventDefault()
    form = event.target

    def field(name):
        return str(form.elements.namedItem(name).value)

    try:
        action = field("action")
        if action == "add":
            product = field("product")
            quantity = int(field("quantity"))
            day = date.fromisoformat(field("date"))
            if product not in PRODUCTS or not 0 < quantity <= 1000000:
                raise ValueError("Select a valid product and positive quantity.")
            cost, price = PRODUCTS[product]
            records.append({"date": day.isoformat(), "product": product,
                            "quantity": quantity, "cost": cost, "price": price})
        elif action == "target":
            new_target = int(field("target"))
            if not 0 < new_target <= 1000000000000:
                raise ValueError("Enter a positive target up to 1 trillion.")
            target = new_target
        elif action == "delete":
            index = int(field("record"))
            if not 0 <= index < len(records):
                raise ValueError("Record not found.")
            records.pop(index)
        else:
            raise ValueError("Invalid action.")
        save()
        refresh()
    except (ValueError, KeyError) as exc:
        refresh(str(exc))


refresh()
