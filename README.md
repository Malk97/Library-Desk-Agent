# 📚 Bookstore AI Agent (Groq + LangChain)

An intelligent bookstore assistant built using **Groq LLMs**, **LangChain**.  
The system understands natural language queries, preprocesses them for clarity, and dynamically uses tools to manage books, orders, pricing, and inventory.


---

## 🏗️ Architecture

[User Message]
    ↓
[Session ID Assignment]
    ↓
[Message Storage] ───→ messages table
    ↓
[Preprocessing]
    ↓
[Agent Reasoning]
    ↓
[Tool Execution] ───→ Database Operations
    ↓
[Tool Call Logging] ───→ tool_calls table
    ↓
[Response Generation]
    ↓
[Response Storage] ───→ messages table
    ↓
[User Display]

---

## 🤖 Models

- **Main Agent LLM:** `llama-3.1-8b-instant`
- **Preprocessing LLM:** `llama-3.1-8b-instant`
- **Temperature:** `0`

Groq Models Documentation:  
https://console.groq.com/docs/models

---

## 🧰 Tools

The agent can dynamically call the following tools:

- `find_books`
- `create_order`
- `order_status`
- `inventory_summary`
- `restock_book`
- `update_price`

Tool definitions are located in:

--

## ERP Database Schema (ERD)
<img width="1536" height="1024" alt="ERP Database Schema" src="https://github.com/user-attachments/assets/0883d184-714d-426a-b3b9-43d91bfd17df" />


