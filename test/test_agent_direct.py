# test_all_tools.py
#you can run this test file to test all the tools of the agent by using <<python path\test_agent_direct.py>>
from server.agents import run_hybrid_agent

print("="*70)
print("TESTING ALL TOOLS")
print("="*70)

# Test 1: find_books (by title)
print("\n📚 TEST 1: Find books by title")
print("-"*70)
try:
    result = run_hybrid_agent("Find books with title Clean Code", use_preprocessing=False)
    print(f"✅ Result: {result}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

# Test 2: find_books (by author)
print("\n📚 TEST 2: Find books by author")
print("-"*70)
try:
    result = run_hybrid_agent("Find books by author Robert C. Martin", use_preprocessing=False)
    print(f"✅ Result: {result}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

# Test 3: create_order
print("\n🛒 TEST 3: Create order")
print("-"*70)
try:
    result = run_hybrid_agent("Create order for customer 4, 5 copies of ISBN 9780132350884", use_preprocessing=False)
    print(f"✅ Result: {result}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

# Test 4: order_status
print("\n📋 TEST 4: Check order status")
print("-"*70)
try:
    #Check the status of all order 
    result = run_hybrid_agent("Check the status of order 1", use_preprocessing=False)
    print(f"✅ Result: {result}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

# Test 5: restock_book
print("\n📦 TEST 5: Restock book")
print("-"*70)
try:
    result = run_hybrid_agent("Restock the book with ISBN 9780134685991 by 10 units", use_preprocessing=False)
    print(f"✅ Result: {result}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

# Test 6: update_price
print("\n💰 TEST 6: Update price")
print("-"*70)
try:
    result = run_hybrid_agent("change the price of The C Programming Language to 34", use_preprocessing=False)
    print(f"✅ Result: {result}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

# Test 7: inventory_summary
print("\n📊 TEST 7: Inventory summary")
print("-"*70)
try:
    result = run_hybrid_agent("Show me all books with stock less than or equal to 4", use_preprocessing=False)
    print(f"✅ Result: {result}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

# Test 8: Complex query with preprocessing
print("\n🧠 TEST 8: Complex query with preprocessing")
print("-"*70)
try:
    result = run_hybrid_agent("wat books do we have by martin?", use_preprocessing=True)
    print(f"✅ Result: {result}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

# Test 9: Edge case - unclear query
print("\n❓ TEST 9: Unclear query")
print("-"*70)
try:
    result = run_hybrid_agent("asdfghjkl", use_preprocessing=True)
    print(f"✅ Result: {result}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

# Test 10: Multiple operations query
print("\n🔄 TEST 10: Multiple operations")
print("-"*70)
try:
    result = run_hybrid_agent("Find all books by Robert C. Martin and show me the inventory of books with low stock and update price of Clean Code to 100", use_preprocessing=False)
    print(f"✅ Result: {result}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

print("="*70)
print("ALL TESTS COMPLETED")
print("="*70)

# Test 10: Multiple operations query
print("\n🔄 TEST 11: Multiple operations")
print("-"*70)
try:
    result = run_hybrid_agent("Restock The Pragmatic Programmer by 10 and list all books by Andrew Hunt.", use_preprocessing=False)
    print(f"✅ Result: {result}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

print("="*70)
print("ALL TESTS COMPLETED")
print("="*70)

# Test 10: Multiple operations query
print("\n🔄 TEST 10: Multiple operations")
print("-"*70)
try:
    result = run_hybrid_agent("What’s the status of order 3?", use_preprocessing=False)
    print(f"✅ Result: {result}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

print("="*70)
print("ALL TESTS COMPLETED")
print("="*70)
 #Test 10: Multiple operations query
print("\n🔄 TEST 10: Multiple operations")
print("-"*70) #Create order for customer 2, 2 copies of ISBN 9780134685991
try:
    result = run_hybrid_agent("Create order for customer 2, 2 copies of ISBN 9780134685991", use_preprocessing=False)
    print(f"✅ Result: {result}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

print("="*70)
print("ALL TESTS COMPLETED")
print("="*70)