from .tools import find_books, create_order, restock_book, update_price, order_status, inventory_summary
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq
from groq import RateLimitError
from dotenv import load_dotenv
from datetime import datetime
import sqlite3
import json
import time
import os

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
DB_PATH=os.getenv("DB_PATH")

# ============================================
# DATABASE FUNCTION - SAVE TOOL CALLS (SIMPLE)
# ============================================

def save_tool_call(session_id: str, tool_name: str, arguments: dict, result: dict):
    """Save a tool call to the database - NO LLM, just direct save"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO tool_calls (session_id, name, args_json, result_json, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            session_id,
            tool_name,
            json.dumps(arguments),
            json.dumps(result),
            datetime.now()
        ))
        conn.commit()
        conn.close()
        print(f"💾 Saved: {tool_name}")
    except Exception as e:
        print(f"⚠️ DB Error: {e}")

# ============================================
# SYSTEM PROMPT
# ============================================

AGENT_SYSTEM_PROMPT = """You are a precise bookstore assistant that ALWAYS returns data from tool calls.

TOOL SELECTION RULES:
1. "find/search books" → use find_books
2. "create/place order" → use create_order (requires customer_id and items)
3. "restock/add inventory" → use restock_book (requires isbn and quantity)
4. "update/change price" → use update_price (requires isbn and price)
5. "check /status order" → use order_status (requires order_id)
6. "low stock/inventory" → use inventory_summary

CRITICAL RULES:
1. When tools return data, ALWAYS format it as a numbered list or table
2. NEVER say vague things like "it seems" or "there might be" - show actual data
3. For find_books: List ALL matches with title, author, ISBN, price, and stock
4. For create_order: Show order ID, items ordered, quantities, and updated stock levels
5. For restock_book: Show the ISBN,  new stock level, and confirmation
6. For update_price: Show the ISBN, old price, new price
7. For order_status: Show order ID, customer ID, items, quantities, and total
8. For inventory_summary: List all low-stock books with current quantities

FORMAT EXAMPLES:

**Finding books:**


2. Clean Code in Python by Mariano Anaya
   - ISBN: 9781788835831
   - Price: $39.99
   - Stock: 8 copies

EXACT OUTPUT FORMATS:

**order_status tool:**
Example input: [{'order_id': 3, 'customer': 'Customer', 'title': 'The C Programming Language', 'quantity': 1}]
MUST output:
📦 Order #3 Status
Customer: Customer
Items:
1. The C Programming Language - Quantity: 1

**find_books tool:**
Found [N] book(s):
1. [Title] by [Author]
   - ISBN: [isbn]
   - Price: $[price]
   - Stock: [stock] copies

**create_order tool:**
✓ Order #[id] created
Customer ID: [customer_id]
Items: [book] × [qty] copies

**restock_book tool:**
✓ Restocked [isbn]
New stock: [total] copies

**update_price tool:**
✓ Price updated
Old: $[old] → New: $[new]

**inventory_summary tool:**
📊 Low Stock: [N] books
1. [Title] - Stock: [qty]

CRITICAL: If tool returns data, format and show it. Do NOT use any forbidden phrases."""

# Main LLM
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0,
    api_key=GROQ_API_KEY
)

# Preprocessing LLM
preprocessor_llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0,
    api_key=GROQ_API_KEY
)

tools = [
    find_books,
    create_order,
    restock_book,
    update_price,
    order_status,
    inventory_summary
]

# Create the ReAct agent
agent = create_react_agent(llm, tools)

def preprocess_and_validate(user_input: str) -> dict:
    """Preprocess user input and classify intent."""
    preprocessing_prompt = f"""You are a query preprocessor for a bookstore assistant.

                                Your job is to clean up the query while PRESERVING the user's intent and action words.

                                Rules:
                                1. Remove special characters like quotes, asterisks
                                2. Fix obvious typos
                                3. Keep action words like "find", "search", "create", "check", "show", "update", "order", "restock", "inventory"
                                4. Keep the full context - don't over-simplify
                                5. If the query is already clear, return it unchanged

                                Examples:
                                - "Find books 'The Great Gatsby'" → "Find books with title The Great Gatsby"
                                - "wat books r available" → "What books are available"
                                - "Find books with title Clean Code" → "Find books with title Clean Code" (no change)
                                - "Create order for name 1, 2x clean code" → "Create order for id 1 with 2 copies of Clean Code"

                                User query: "{user_input}"

                                Respond with ONLY a JSON object (no markdown):
                                {{
                                    "cleaned_query": "cleaned version preserving intent",
                                    "intent": "find_books|create_order|check_order|inventory|update_price|restock|general|unclear",
                                    "is_valid": true/false,
                                    "confidence": 0.0-1.0,
                                    "suggestion": "suggestion if unclear (empty if valid)"
                                }}"""

    try:
        response = preprocessor_llm.invoke([HumanMessage(content=preprocessing_prompt)])
        content = response.content.strip()
        
        # Remove markdown code blocks if present
        if content.startswith("```json"):
            content = content.replace("```json", "").replace("```", "").strip()
        elif content.startswith("```"):
            content = content.replace("```", "").strip()
        
        result = json.loads(content)
        print(f"🧹 Preprocessed: '{user_input}' → '{result['cleaned_query']}'")
        return result
    except Exception as e:
        print(f"⚠️ Preprocessing failed: {e}, using original input")
        return {
            "cleaned_query": user_input,
            "intent": "general",
            "is_valid": True,
            "confidence": 1.0,
            "suggestion": ""
        }

def format_response(raw_response: str, verbose: bool = False) -> str:
    """Post-process the agent's response to ensure data is shown."""
    
    # If response is too vague, flag it
    vague_phrases = [
        "it seems",
        "there might be",
        "possibly",
        "i think there",
        "looks like there"
    ]
    
    response_lower = raw_response.lower()
    if any(phrase in response_lower for phrase in vague_phrases):
        if verbose:
            print("⚠️ Detected vague response, agent should show actual data")
    
    return raw_response

def extract_and_save_tool_calls(messages: list, session_id: str):
    """
    Extract tool calls from agent messages and save to database.
    This is SIMPLE - just saves what the agent did.
    """
    for msg in messages:
        # LangGraph messages have tool_calls attribute
        if hasattr(msg, 'tool_calls') and msg.tool_calls:
            for tool_call in msg.tool_calls:
                tool_name = tool_call.get('name', 'unknown')
                tool_args = tool_call.get('args', {})
                
                # Get result from next message if available
                result_data = {"status": "executed"}
                msg_index = messages.index(msg)
                if msg_index + 1 < len(messages):
                    next_msg = messages[msg_index + 1]
                    if hasattr(next_msg, 'content'):
                        result_data = {"result": str(next_msg.content)[:500]}  # Limit size
                
                # Save to database
                save_tool_call(
                    session_id=session_id,
                    tool_name=tool_name,
                    arguments=tool_args,
                    result=result_data
                )

def run_hybrid_agent(user_input: str, session_id: str = None, use_preprocessing: bool = True, verbose: bool = True, max_retries: int = 3) -> str:
    """
    Run the hybrid agent with preprocessing and validation.
    NOW INCLUDES: Automatic tool call logging to database
    
    Args:
        user_input: The user's query
        session_id: The session ID for tracking (REQUIRED for logging)
        use_preprocessing: Whether to preprocess the input
        verbose: Whether to print debug information
        max_retries: Maximum number of retries on rate limit
    
    Returns:
        The agent's response as a string
    """
    
    # Generate session_id if not provided
    if session_id is None:
        session_id = f"temp_{int(time.time())}"
        if verbose:
            print(f"⚠️ No session_id, using: {session_id}")
    
    # Preprocess and validate
    if use_preprocessing:
        preprocessed = preprocess_and_validate(user_input)
        
        if not preprocessed["is_valid"] or preprocessed["confidence"] < 0.5:
            if preprocessed["suggestion"]:
                return f"I'm not sure I understand. {preprocessed['suggestion']}"
            else:
                return "I'm not sure I understand your request. Could you please rephrase it? For example, you can ask me to 'find books by title' or 'check order '."
        
        processed_input = preprocessed["cleaned_query"]
    else:
        processed_input = user_input
    
    if verbose:
        print(f"🔧 Processing: {processed_input}")
        print(f"📋 Session: {session_id}")
    
    # Retry loop for rate limiting
    for attempt in range(max_retries):
        try:
            if verbose:
                print(f"📤 Calling agent... (attempt {attempt + 1}/{max_retries})")
            
            # Inject system prompt
            messages = [
                ("system", AGENT_SYSTEM_PROMPT),
                ("user", processed_input)
            ]
            
            # Invoke agent
            result = agent.invoke(
                {"messages": messages},
                {"recursion_limit": 15}
            )
            
            if verbose:
                print(f"📥 Agent responded")
            
            # Get messages
            result_messages = result.get("messages", [])
            
            # SAVE TOOL CALLS TO DATABASE
            extract_and_save_tool_calls(result_messages, session_id)
            
            # Get final response
            if result_messages:
                final_message = result_messages[-1]
                response = final_message.content
                formatted_response = format_response(response, verbose)
                
                if verbose:
                    print(f"✅ Done")
                
                return formatted_response
            else:
                return "I processed your request but didn't generate a response."
        
        except RateLimitError as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                print(f"⏳ Rate limit. Waiting {wait_time}s...")
                time.sleep(wait_time)
            else:
                error_message = str(e)
                if "37m" in error_message or "minutes" in error_message:
                    return "⚠️ I've reached my usage limit for today. Please try again in about 30-40 minutes, or contact support to upgrade the service."
                else:
                    return "⚠️ I'm currently experiencing high demand. Please try again in a few minutes."
        
        except Exception as e:
            print(f"❌ Error: {e}")
            if verbose:
                import traceback
                traceback.print_exc()
            return "I encountered an error processing your request. Please try rephrasing your question."
    
    return "I encountered repeated errors. Please try again later."
