try:
    from flask import Flask
    print("✓ Flask is successfully installed!")
    print("✓ You can now run your resume analyzer")
except ImportError as e:
    print("✗ Flask is NOT installed")
    print(f"Error: {e}")