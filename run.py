import os
from dotenv import load_dotenv
from app import create_app, socketio

# Load environment variables
load_dotenv()

app = create_app(os.getenv('FLASK_CONFIG') or 'default')

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)