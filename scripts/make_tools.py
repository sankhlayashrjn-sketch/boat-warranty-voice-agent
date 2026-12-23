"""Writes the six Bolna tool files. The Mesa key stays a placeholder here."""
import json, pathlib
BASE = "https://api-production-ace1b4c4.up.railway.app/v1/d2c/"
S = lambda d: {"type": "string", "description": d}
ISSUE = ("One of: no_sound, not_charging, bluetooth_pairing, battery_drain, physical_damage, water_damage. "
         "Use physical_damage if the product is cracked or broken, water_damage if it got wet.")
T = [
 ("verify_customer", "GET", "customers",
  "Use this first, as soon as the caller has told you both their mobile number and their delivery pincode. It verifies the caller and returns their name and orders. If verified is false, ask for the pincode again; never share order details before verified is true.",
  "Thank you. One moment while I find your orders.",
  {"phone": S("Caller's 10-digit mobile number, digits only, for example 9200000301."),
   "pincode": S("6-digit delivery pincode the caller says, digits only, for example 560102.")}, []),
 ("get_order_status", "GET", "orders",
  "Use this when the caller asks where their order is, or when you need the product, delivery date or warranty end date of one order. Call it only after verify_customer, with an order_id from that result.",
  "Let me check that order for you.",
  {"order_id": S("Order ID from verify_customer, in the format BOAT-482301.")}, []),
 ("check_warranty", "GET", "warranty",
  "Use this after the caller has said which order is faulty and what is wrong with it. It says whether a free replacement is possible. Map the caller's words to one issue value. Do not offer a replacement unless eligible is true.",
  "Let me check your warranty.",
  {"order_id": S("Order ID from verify_customer, for example BOAT-482301."), "issue": S(ISSUE)}, []),
 ("get_pickup_slots", "GET", "pickup-slots",
  "Use this only after check_warranty returned eligible true and the caller wants a replacement. It lists the pickup dates and slots for the caller's pincode. Let the caller choose. If serviceable is false, offer to raise a ticket instead.",
  "Let me see when our courier can pick it up.",
  {"pincode": S("6-digit pincode from verify_customer.")}, []),
 ("book_replacement", "POST", "replacements",
  "Use this only after you read back the product, issue, pickup date and slot and the caller said a clear yes. Never call it on 'maybe', 'let me think' or silence. Call it once. Then read the replacement number back slowly.",
  "Perfect. I am booking your replacement now.",
  {"order_id": S("Order ID, for example BOAT-482301."), "issue": S("Same issue value you sent to check_warranty."),
   "pickup_date": S("Date the caller chose from get_pickup_slots, in YYYY-MM-DD format, for example 2026-12-24."),
   "slot": S("Slot the caller chose: morning, afternoon or evening.")}, []),
 ("raise_ticket", "POST", "tickets",
  "Use this before any transfer to a human, or when you cannot solve the problem: the caller is angry or asks for a person, the product arrived damaged, the wrong item came, they want a refund, the issue is not covered, there is no pickup at their pincode, the line is too bad, or the system keeps failing. Confirm the summary with the caller first.",
  "I understand. Let me raise this with a specialist right away.",
  {"phone": S("Caller's 10-digit mobile number."),
   "reason": S("One of: damaged_on_arrival, wrong_item, refund_request, angry_customer, other."),
   "summary": S("One or two sentences: what the caller said and what you already tried."),
   "order_id": S("Order ID if known, for example BOAT-482303. Leave empty if not known.")}, ["order_id"]),
]
out = pathlib.Path(__file__).resolve().parent.parent / "agent" / "tools"
for i, (name, method, path, desc, filler, props, optional) in enumerate(T, 1):
    tool = {"name": name, "description": desc, "pre_call_message": filler,
            "parameters": {"type": "object", "properties": props, "required": [p for p in props if p not in optional]},
            "key": "custom_task",
            "value": {"method": method, "param": {p: f"%({p})s" for p in props}, "url": BASE + path,
                      "api_token": "Bearer YOUR_MESA_API_KEY", "headers": {}}}
    (out / f"{i}_{name}.json").write_text(json.dumps(tool, indent=2) + "\n", encoding="utf-8")
