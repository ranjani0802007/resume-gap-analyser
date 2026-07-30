from flask import Flask

app = Flask(__name__)

@app.route('/')
def home():
    return '<h1>Flask is Working!</h1><p>If you see this, Flask is installed correctly.</p>'

if __name__ == '__main__':
    print("\n" + "="*50)
    print("✅ SIMPLE TEST SERVER STARTING")
    print("📌 Open your browser and go to: http://127.0.0.1:5000")
    print("="*50 + "\n")
    app.run(debug=True, port=5000)