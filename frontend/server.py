from flask import Flask, send_from_directory
import os

app = Flask(__name__)

# Serve the frontend
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

# Serve static files
@app.route('/<path:path>')
def static_files(path):
    return send_from_directory('.', path)

if __name__ == '__main__':
    port = int(os.environ.get('FRONTEND_PORT', 3000))
    app.run(host='0.0.0.0', port=port, debug=True)