# test.py
print("1. Starting test script...")

try:
    from flask import Flask
    print("2. Flask imported successfully")
except Exception as e:
    print(f"2. Error importing Flask: {e}")

print("3. Creating Flask app...")
app = Flask(__name__)

print("4. Defining route...")
@app.route('/')
def hello():
    return "Hello World! Flask is working!"

print("5. About to run the app...")

if __name__ == "__main__":
    print("6. Inside main block...")
    print("7. Attempting to start server on port 5000...")
    app.run(debug=True, port=5000)
    print("8. Server stopped")