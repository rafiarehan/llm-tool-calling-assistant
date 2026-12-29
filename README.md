# Tool Calling Assistant

A small command-line assistant built with Python and Gemini function calling.
Made during the Big Brains Generative AI Internship.

## The tool
`check_order_status(order_id)` returns the status of a fictional order.

## Flow
1. The user asks a question.
2. The model decides if the tool is needed and gives the tool name and order ID.
3. The program runs the function (the model never runs code itself).
4. The result is sent back to the model.
5. The model writes the final answer.

## Test cases
- `Where is order ORD-101?` (tool needed)
- `What is an online shop?` (no tool needed)
- `Where is order ORD-999?` (order not found)

## How to run
1. `pip install google-genai`
2. `python tool_assistant.py`
3. Paste your own Gemini API key when asked. Type `exit` to stop.
