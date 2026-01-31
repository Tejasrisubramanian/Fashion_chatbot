# Backend/agent.py
import os
import google.generativeai as genai
from Backend.llm_tools import TOOL_SCHEMAS, TOOL_FUNCTIONS
from sqlalchemy.orm import Session

# Load Gemini API key from env
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise RuntimeError("❌ GEMINI_API_KEY not set in environment variables")

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel(
    model_name="gemini-1.5-flash",   # free tier
    tools=TOOL_SCHEMAS,
    system_instruction="""
You are an e-commerce assistant.
Your ONLY way to answer user queries is by calling one of the available tools:
- search_products_tool
- recommend_products_tool
- track_order_tool
- place_order_tool

Do not answer directly in plain text unless the user explicitly asks for a casual greeting.
Always return the tool call that best matches the query.
"""
)

def run_agent(user_query: str, db: Session, user_id: int | None = None):
    """
    Run user query through Gemini + tool calling (sync-safe).
    Supports optional user_id for recommendations/orders.
    """
    response = model.generate_content(user_query)

    print("🔍 Gemini raw response:", response)  # Debug log

    if response.candidates and response.candidates[0].content.parts:
        for part in response.candidates[0].content.parts:
            if hasattr(part, "function_call"):
                fn_call = part.function_call
                fn_name = fn_call.name or ""   # ✅ make sure it's a string

                # ✅ Skip if tool name is empty or unknown
                if not fn_name or fn_name not in TOOL_FUNCTIONS:
                    print(f"⚠️ Skipping invalid tool call: {fn_name}")
                    continue

                fn_args = dict(fn_call.args or {})  # safe default {}

                # ✅ Add user_id automatically if tool requires it
                if "user_id" in TOOL_FUNCTIONS[fn_name].__code__.co_varnames and user_id:
                    fn_args.setdefault("user_id", user_id)

                print(f"🛠 Tool call detected: {fn_name}({fn_args})")

                # Execute the tool function
                result = TOOL_FUNCTIONS[fn_name](db=db, **fn_args)
                return {"answer": f"Here are the results from {fn_name}.", "products": result}

    # Fallback → if no tool call happened
    return {"answer": response.text or "Sorry, I couldn’t process that.", "products": []}
