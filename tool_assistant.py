import json
import os
import time
from getpass import getpass
from google import genai

api_key = os.environ.get("GEMINI_API_KEY") or getpass("Paste your API key (hidden): ")
client = genai.Client(api_key=api_key)

# Fictional data
ORDERS = {
    "ORD-101": {"item": "Headphones", "status": "Shipped", "arrives": "in 2 days"},
    "ORD-102": {"item": "Keyboard", "status": "Processing", "arrives": "in 5 days"},
    "ORD-103": {"item": "Mouse", "status": "Delivered", "arrives": "already delivered"},
}


# The real function. Only our program runs it.
def check_order_status(order_id):
    order = ORDERS.get(order_id.strip().upper())
    if order is None:
        return {"error": "Order not found"}
    return order


# The description the model sees
order_tool = {
    "type": "function",
    "name": "check_order_status",
    "description": "Gets the status of a customer's order using the order ID.",
    "parameters": {
        "type": "object",
        "properties": {"order_id": {"type": "string", "description": "Example: ORD-101"}},
        "required": ["order_id"],
    },
}


def send(data, previous_id=None):
    for attempt in range(3):
        try:
            return client.interactions.create(
                model="gemini-3.5-flash",
                system_instruction=(
                    "You are a shop assistant. Use simple words. Never invent order "
                    "details. If an order is not found, say so."
                ),
                input=data,
                tools=[order_tool],
                previous_interaction_id=previous_id,
            )
        except Exception as error:
            if attempt == 2:
                raise
            print("Problem, trying again...", type(error).__name__)
            time.sleep(5)


def ask(question):
    print("\nUser:", question)
    reply = send(question)
    results = []
    for step in reply.steps:
        if step.type != "function_call":
            continue
        print(f"AI requests tool: {step.name}({step.arguments})")
        if step.name == "check_order_status":  # only allowed tools can run
            result = check_order_status(**step.arguments)
        else:
            result = {"error": "Unknown tool"}
        print("App ran the function. Result:", result)
        results.append({
            "type": "function_result",
            "name": step.name,
            "call_id": step.id,
            "result": [{"type": "text", "text": json.dumps(result)}],
        })
    if results:
        reply = send(results, reply.id)  # send the result back to the model
    else:
        print("No tool needed.")
    print("AI:", reply.output_text)


def safe_ask(question):
    try:
        ask(question)
    except Exception as error:
        print("Error:", error)


for q in [
    "Where is order ORD-101?",       # needs the tool
    "What is an online shop?",       # no tool needed
    "Where is order ORD-999?",       # order does not exist
]:
    safe_ask(q)

while True:
    q = input("\nAsk a question (or type exit): ").strip()
    if q.lower() == "exit":
        break
    if q:
        safe_ask(q)
