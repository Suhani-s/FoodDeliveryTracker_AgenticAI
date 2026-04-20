from flask import Flask, render_template, request, jsonify, session
import json
import random
import uuid
from datetime import datetime, timedelta

app = Flask(__name__)
app.secret_key = "food_delivery_agent_secret_2026"

# ─────────────────────────────────────────────
# MOCK DATABASE
# ─────────────────────────────────────────────

RESTAURANTS = {
    "R001": {"name": "Spice Garden", "cuisine": "Indian", "rating": 4.5, "avg_prep_time": 25},
    "R002": {"name": "Tokyo Bites",  "cuisine": "Japanese", "rating": 4.7, "avg_prep_time": 20},
    "R003": {"name": "Pizza Palace", "cuisine": "Italian",  "rating": 4.2, "avg_prep_time": 30},
    "R004": {"name": "Burger Barn",  "cuisine": "American", "rating": 4.3, "avg_prep_time": 15},
    "R005": {"name": "Green Bowl",   "cuisine": "Vegan",    "rating": 4.6, "avg_prep_time": 20},
}

MENU_ITEMS = {
    "R001": [
        {"id": "M001", "name": "Butter Chicken",   "price": 280, "category": "Main"},
        {"id": "M002", "name": "Paneer Tikka",     "price": 220, "category": "Starter"},
        {"id": "M003", "name": "Biryani",           "price": 320, "category": "Main"},
        {"id": "M004", "name": "Garlic Naan",       "price": 60,  "category": "Bread"},
    ],
    "R002": [
        {"id": "M005", "name": "Sushi Platter",    "price": 450, "category": "Main"},
        {"id": "M006", "name": "Ramen Bowl",        "price": 350, "category": "Main"},
        {"id": "M007", "name": "Gyoza (6 pcs)",     "price": 180, "category": "Starter"},
    ],
    "R003": [
        {"id": "M008", "name": "Margherita Pizza", "price": 299, "category": "Main"},
        {"id": "M009", "name": "Pasta Arrabiata",  "price": 260, "category": "Main"},
        {"id": "M010", "name": "Garlic Bread",      "price": 120, "category": "Side"},
    ],
    "R004": [
        {"id": "M011", "name": "Classic Burger",   "price": 199, "category": "Main"},
        {"id": "M012", "name": "Double Smash",      "price": 279, "category": "Main"},
        {"id": "M013", "name": "Loaded Fries",      "price": 149, "category": "Side"},
    ],
    "R005": [
        {"id": "M014", "name": "Buddha Bowl",      "price": 320, "category": "Main"},
        {"id": "M015", "name": "Avocado Toast",    "price": 180, "category": "Breakfast"},
        {"id": "M016", "name": "Green Smoothie",   "price": 120, "category": "Drink"},
    ],
}

ORDER_STATUSES = [
    "Order Placed",
    "Payment Confirmed",
    "Restaurant Accepted",
    "Preparing Your Food",
    "Quality Check",
    "Out for Delivery",
    "Delivered"
]

AGENTS = [
    {"id": "A001", "name": "Ravi Kumar",  "rating": 4.8, "vehicle": "Bike"},
    {"id": "A002", "name": "Priya Singh", "rating": 4.9, "vehicle": "Bike"},
    {"id": "A003", "name": "Arjun Das",   "rating": 4.6, "vehicle": "Scooter"},
]

# In-memory order store (simulates a database)
orders_db = {}


# ─────────────────────────────────────────────
# AGENT TOOLS (functions the AI agent can call)
# ─────────────────────────────────────────────

def tool_get_order_status(order_id: str) -> dict:
    """Tool: Retrieve real-time order status."""
    order_id = order_id.strip().upper()
    if order_id in orders_db:
        o = orders_db[order_id]
        idx = o["status_index"]
        eta_min = max(0, o["eta"] - (datetime.now() - o["placed_at"]).seconds // 60)
        return {
            "found": True,
            "order_id": order_id,
            "restaurant": o["restaurant"],
            "items": o["items"],
            "total": o["total"],
            "status": ORDER_STATUSES[idx],
            "status_step": idx + 1,
            "total_steps": len(ORDER_STATUSES),
            "agent": o.get("agent"),
            "eta_minutes": eta_min,
            "placed_at": o["placed_at"].strftime("%I:%M %p"),
        }
    return {"found": False, "order_id": order_id}


def tool_place_order(restaurant_id: str, item_ids: list, address: str) -> dict:
    """Tool: Place a new food order."""
    if restaurant_id not in RESTAURANTS:
        return {"success": False, "reason": "Restaurant not found."}

    menu = MENU_ITEMS.get(restaurant_id, [])
    menu_map = {item["id"]: item for item in menu}

    selected = []
    total = 0
    for iid in item_ids:
        if iid in menu_map:
            selected.append(menu_map[iid])
            total += menu_map[iid]["price"]

    if not selected:
        return {"success": False, "reason": "No valid items selected."}

    order_id = "ORD" + str(random.randint(10000, 99999))
    agent = random.choice(AGENTS)
    prep = RESTAURANTS[restaurant_id]["avg_prep_time"]
    eta = prep + random.randint(15, 30)

    orders_db[order_id] = {
        "restaurant": RESTAURANTS[restaurant_id]["name"],
        "restaurant_id": restaurant_id,
        "items": [i["name"] for i in selected],
        "total": total + 40,  # delivery charge
        "status_index": 0,
        "agent": agent,
        "eta": eta,
        "placed_at": datetime.now(),
        "address": address,
    }

    return {
        "success": True,
        "order_id": order_id,
        "restaurant": RESTAURANTS[restaurant_id]["name"],
        "items": [i["name"] for i in selected],
        "subtotal": total,
        "delivery_fee": 40,
        "total": total + 40,
        "agent": agent["name"],
        "eta_minutes": eta,
    }


def tool_list_restaurants(cuisine_filter: str = "") -> dict:
    """Tool: List available restaurants, optionally filtered by cuisine."""
    results = []
    for rid, r in RESTAURANTS.items():
        if cuisine_filter.lower() in r["cuisine"].lower() or not cuisine_filter:
            results.append({
                "id": rid,
                "name": r["name"],
                "cuisine": r["cuisine"],
                "rating": r["rating"],
                "prep_time": r["avg_prep_time"],
            })
    return {"restaurants": results}


def tool_get_menu(restaurant_id: str) -> dict:
    """Tool: Get menu for a specific restaurant."""
    restaurant_id = restaurant_id.upper()
    if restaurant_id not in RESTAURANTS:
        return {"found": False}
    return {
        "found": True,
        "restaurant": RESTAURANTS[restaurant_id]["name"],
        "menu": MENU_ITEMS.get(restaurant_id, [])
    }


def tool_advance_order_status(order_id: str) -> dict:
    """Tool: Simulate order progression (for demo purposes)."""
    order_id = order_id.strip().upper()
    if order_id in orders_db:
        o = orders_db[order_id]
        if o["status_index"] < len(ORDER_STATUSES) - 1:
            o["status_index"] += 1
            return {"success": True, "new_status": ORDER_STATUSES[o["status_index"]]}
        return {"success": False, "reason": "Order already delivered."}
    return {"success": False, "reason": "Order not found."}


def tool_cancel_order(order_id: str) -> dict:
    """Tool: Cancel an order (only if not yet out for delivery)."""
    order_id = order_id.strip().upper()
    if order_id in orders_db:
        o = orders_db[order_id]
        if o["status_index"] >= 5:  # Out for delivery or beyond
            return {"success": False, "reason": "Cannot cancel — order is already out for delivery or delivered."}
        del orders_db[order_id]
        return {"success": True, "message": f"Order {order_id} has been cancelled. Refund will be processed in 3–5 business days."}
    return {"success": False, "reason": f"Order {order_id} not found."}


def tool_raise_complaint(order_id: str, complaint: str) -> dict:
    """Tool: Log a complaint against an order."""
    order_id = order_id.strip().upper()
    ticket_id = "TKT" + str(random.randint(1000, 9999))
    if order_id in orders_db:
        return {
            "success": True,
            "ticket_id": ticket_id,
            "message": f"Complaint registered (Ticket: {ticket_id}). Our support team will reach out within 24 hours.",
            "complaint": complaint
        }
    return {"success": False, "reason": "Order not found."}


# ─────────────────────────────────────────────
# AGENTIC AI ENGINE (rule-based with tool calls)
# ─────────────────────────────────────────────

class FoodDeliveryAgent:
    """
    Agentic AI that interprets user intent, selects tools,
    executes them, and formulates natural language responses.
    """

    def __init__(self):
        self.tools = {
            "get_order_status":    tool_get_order_status,
            "place_order":         tool_place_order,
            "list_restaurants":    tool_list_restaurants,
            "get_menu":            tool_get_menu,
            "advance_order":       tool_advance_order_status,
            "cancel_order":        tool_cancel_order,
            "raise_complaint":     tool_raise_complaint,
        }

    def detect_intent(self, message: str, context: dict) -> tuple:
        """Step 1 — Understand what the user wants."""
        msg = message.lower()

        if any(k in msg for k in ["track", "status", "where is", "where's", "my order", "eta", "how long"]):
            # Extract order ID from message
            words = message.upper().split()
            order_id = next((w for w in words if w.startswith("ORD")), context.get("last_order_id"))
            return "track_order", {"order_id": order_id}

        if any(k in msg for k in ["cancel", "cancell"]):
            words = message.upper().split()
            order_id = next((w for w in words if w.startswith("ORD")), context.get("last_order_id"))
            return "cancel_order", {"order_id": order_id}

        if any(k in msg for k in ["complaint", "wrong", "missing", "cold food", "late", "issue", "problem", "bad"]):
            words = message.upper().split()
            order_id = next((w for w in words if w.startswith("ORD")), context.get("last_order_id"))
            return "raise_complaint", {"order_id": order_id, "complaint": message}

        if any(k in msg for k in ["menu", "what do you serve", "what's available", "items", "food items"]):
            words = message.upper().split()
            rest_id = next((w for w in words if w.startswith("R0")), context.get("viewing_restaurant"))
            return "view_menu", {"restaurant_id": rest_id}

        if any(k in msg for k in ["restaurant", "place to eat", "cuisin", "order from", "show me"]):
            cuisine = ""
            for c in ["indian", "japanese", "italian", "american", "vegan"]:
                if c in msg:
                    cuisine = c
                    break
            return "list_restaurants", {"cuisine": cuisine}

        if any(k in msg for k in ["place order", "order now", "i want to order", "add to cart"]):
            return "place_order", {}

        if any(k in msg for k in ["advance", "next status", "update order", "progress order"]):
            words = message.upper().split()
            order_id = next((w for w in words if w.startswith("ORD")), context.get("last_order_id"))
            return "advance_order", {"order_id": order_id}

        if any(k in msg for k in ["hello", "hi", "hey", "help", "what can you"]):
            return "greet", {}

        return "unknown", {}

    def run(self, message: str, context: dict) -> tuple:
        """Step 2 — Select tool, execute it, format response."""
        intent, params = self.detect_intent(message, context)
        tool_used = None
        tool_result = {}
        response = ""

        # ── GREET ──
        if intent == "greet":
            response = (
                "👋 Hello! I'm your **FoodieBot** — your AI delivery assistant.\n\n"
                "Here's what I can help you with:\n"
                "- 🍽️ **Browse restaurants** — *'Show me restaurants'*\n"
                "- 📋 **View menu** — *'Menu for R001'*\n"
                "- 🛒 **Track your order** — *'Track ORD12345'*\n"
                "- ❌ **Cancel an order** — *'Cancel ORD12345'*\n"
                "- 📣 **Raise a complaint** — *'Complaint about ORD12345'*\n"
                "- ⏩ **Simulate progress** — *'Advance ORD12345'*\n\n"
                "What would you like to do?"
            )

        # ── LIST RESTAURANTS ──
        elif intent == "list_restaurants":
            tool_used = "list_restaurants"
            tool_result = self.tools["list_restaurants"](params.get("cuisine", ""))
            rlist = tool_result["restaurants"]
            lines = [f"🍴 **Available Restaurants**\n"]
            for r in rlist:
                lines.append(
                    f"**{r['id']}** — {r['name']} ({r['cuisine']}) | ⭐ {r['rating']} | ⏱ ~{r['prep_time']} min prep"
                )
            lines.append("\n💡 Try: *'Menu for R001'* to see their dishes.")
            response = "\n".join(lines)
            context["last_restaurant_list"] = [r["id"] for r in rlist]

        # ── VIEW MENU ──
        elif intent == "view_menu":
            rid = params.get("restaurant_id")
            if not rid:
                response = "❓ Which restaurant? Please mention the restaurant ID (e.g., *'Menu for R001'*)"
            else:
                tool_used = "get_menu"
                tool_result = self.tools["get_menu"](rid)
                if tool_result["found"]:
                    context["viewing_restaurant"] = rid.upper()
                    lines = [f"📋 **Menu — {tool_result['restaurant']}**\n"]
                    for item in tool_result["menu"]:
                        lines.append(f"**{item['id']}** — {item['name']} | ₹{item['price']} | {item['category']}")
                    lines.append("\n💡 To order: *'Place order from R001 items M001,M003 to 123 Main St'*")
                    response = "\n".join(lines)
                else:
                    response = f"❌ Restaurant **{rid}** not found. Try *'Show me restaurants'*."

        # ── PLACE ORDER ──
        elif intent == "place_order":
            msg = message
            # Parse: "place order from R001 items M001,M002 to 45 MG Road"
            try:
                rest_id = next((w.upper() for w in msg.split() if w.upper().startswith("R0")), None)
                items_str = ""
                if "items" in msg.lower():
                    after = msg.lower().split("items")[-1].split("to")[0]
                    items_str = after.strip().upper()
                item_ids = [i.strip() for i in items_str.replace(",", " ").split() if i.strip().startswith("M")]
                address = msg.split(" to ")[-1].strip() if " to " in msg else "Default Address"

                if not rest_id or not item_ids:
                    response = (
                        "🛒 To place an order, say:\n"
                        "*'Place order from R001 items M001,M003 to 45 MG Road'*\n\n"
                        "First, check the menu: *'Menu for R001'*"
                    )
                else:
                    tool_used = "place_order"
                    tool_result = self.tools["place_order"](rest_id, item_ids, address)
                    if tool_result["success"]:
                        context["last_order_id"] = tool_result["order_id"]
                        items_joined = ", ".join(tool_result["items"])
                        response = (
                            f"✅ **Order Placed Successfully!**\n\n"
                            f"📦 **Order ID:** `{tool_result['order_id']}`\n"
                            f"🍽️ **Restaurant:** {tool_result['restaurant']}\n"
                            f"🥘 **Items:** {items_joined}\n"
                            f"💰 **Subtotal:** ₹{tool_result['subtotal']} + ₹40 delivery = **₹{tool_result['total']}**\n"
                            f"🛵 **Delivery Agent:** {tool_result['agent']}\n"
                            f"⏱ **Estimated Time:** {tool_result['eta_minutes']} minutes\n\n"
                            f"💡 Track your order: *'Track {tool_result['order_id']}'*"
                        )
                    else:
                        response = f"❌ Could not place order: {tool_result['reason']}"
            except Exception as e:
                response = "❌ Couldn't parse your order. Try: *'Place order from R001 items M001,M003 to 45 MG Road'*"

        # ── TRACK ORDER ──
        elif intent == "track_order":
            order_id = params.get("order_id")
            if not order_id:
                response = "❓ Please include your Order ID (e.g., *'Track ORD12345'*)"
            else:
                tool_used = "get_order_status"
                tool_result = self.tools["get_order_status"](order_id)
                if tool_result["found"]:
                    context["last_order_id"] = order_id
                    step = tool_result["status_step"]
                    total = tool_result["total_steps"]
                    progress = "🟢" * step + "⚪" * (total - step)
                    items_joined = ", ".join(tool_result["items"])
                    agent_info = ""
                    if tool_result.get("agent"):
                        a = tool_result["agent"]
                        agent_info = f"\n🛵 **Agent:** {a['name']} (⭐ {a['rating']})"
                    response = (
                        f"📍 **Order Status — `{order_id}`**\n\n"
                        f"{progress}\n"
                        f"**Step {step}/{total}:** {tool_result['status']}\n\n"
                        f"🍽️ **Restaurant:** {tool_result['restaurant']}\n"
                        f"🥘 **Items:** {items_joined}\n"
                        f"💰 **Total Paid:** ₹{tool_result['total']}"
                        f"{agent_info}\n"
                        f"⏱ **ETA:** ~{tool_result['eta_minutes']} min\n"
                        f"🕐 **Placed At:** {tool_result['placed_at']}\n\n"
                        f"💡 *'Advance {order_id}'* to simulate next step."
                    )
                else:
                    response = f"❌ Order **{order_id}** not found. Please check your order ID."

        # ── ADVANCE STATUS ──
        elif intent == "advance_order":
            order_id = params.get("order_id")
            if not order_id:
                response = "❓ Please include your Order ID (e.g., *'Advance ORD12345'*)"
            else:
                tool_used = "advance_order"
                tool_result = self.tools["advance_order"](order_id)
                if tool_result["success"]:
                    response = f"⏩ Order **{order_id}** advanced to: **{tool_result['new_status']}**\n\n💡 *'Track {order_id}'* to see full status."
                else:
                    response = f"❌ {tool_result['reason']}"

        # ── CANCEL ORDER ──
        elif intent == "cancel_order":
            order_id = params.get("order_id")
            if not order_id:
                response = "❓ Please include your Order ID (e.g., *'Cancel ORD12345'*)"
            else:
                tool_used = "cancel_order"
                tool_result = self.tools["cancel_order"](order_id)
                if tool_result["success"]:
                    response = f"✅ {tool_result['message']}"
                else:
                    response = f"❌ {tool_result['reason']}"

        # ── RAISE COMPLAINT ──
        elif intent == "raise_complaint":
            order_id = params.get("order_id")
            complaint = params.get("complaint", message)
            if not order_id:
                response = "❓ Please include your Order ID in the complaint (e.g., *'Complaint about ORD12345 — food was cold'*)"
            else:
                tool_used = "raise_complaint"
                tool_result = self.tools["raise_complaint"](order_id, complaint)
                if tool_result["success"]:
                    response = (
                        f"📣 **Complaint Registered**\n\n"
                        f"🎫 **Ticket ID:** `{tool_result['ticket_id']}`\n"
                        f"📝 **Issue:** {tool_result['complaint']}\n\n"
                        f"{tool_result['message']}"
                    )
                else:
                    response = f"❌ {tool_result['reason']}"

        # ── UNKNOWN ──
        else:
            response = (
                "🤔 I didn't quite catch that. Here are things I can help with:\n\n"
                "- *'Show me restaurants'*\n"
                "- *'Menu for R002'*\n"
                "- *'Place order from R001 items M001,M002 to 123 MG Road'*\n"
                "- *'Track ORD12345'*\n"
                "- *'Advance ORD12345'*\n"
                "- *'Cancel ORD12345'*\n"
                "- *'Complaint about ORD12345 — missing item'*"
            )

        return response, tool_used, tool_result


agent = FoodDeliveryAgent()


# ─────────────────────────────────────────────
# FLASK ROUTES
# ─────────────────────────────────────────────

@app.route("/")
def index():
    session.clear()
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message = data.get("message", "").strip()
    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    context = session.get("context", {})
    response, tool_used, tool_result = agent.run(user_message, context)
    session["context"] = context
    session.modified = True

    return jsonify({
        "response": response,
        "tool_used": tool_used,
        "tool_result": tool_result,
    })


@app.route("/orders", methods=["GET"])
def get_orders():
    result = []
    for oid, o in orders_db.items():
        result.append({
            "id": oid,
            "restaurant": o["restaurant"],
            "status": ORDER_STATUSES[o["status_index"]],
            "total": o["total"],
            "placed_at": o["placed_at"].strftime("%I:%M %p"),
        })
    return jsonify(result)


if __name__ == "__main__":
    print("🍕 Food Delivery Tracking System — Agentic AI")
    print("📡 Running at http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
