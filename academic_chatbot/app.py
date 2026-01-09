from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import webbrowser
import threading
import time
import os
from database import Database

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a random secret key

class AcademicChatbot:
    def __init__(self):
        self.db = Database()
    
    def find_best_match(self, user_query):
        """Find the best matching answer from FAQ table"""
        results = self.db.search_faq(user_query)
        
        if results:
            return results[0]['answer']
        else:
            return "I'm sorry, I couldn't find information about that in our FAQ. Please contact the admin office for specific queries or try rephrasing your question."
    
    def get_response(self, user_message, session_id, user_id=None):
        """Generate response for user message"""
        response = self.find_best_match(user_message)
        
        # Save conversation to database
        self.db.save_chat(user_message, response, session_id, user_id)
        
        return response

# Initialize chatbot
chatbot = AcademicChatbot()

def open_browser():
    """Wait for server to start and then open the browser"""
    time.sleep(2)
    webbrowser.open_new('http://127.0.0.1:5000/')
    print("✅ Browser opened automatically!")

# Authentication routes
@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('chatbot_page'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            return render_template('login.html', error='Please fill all fields')
        
        user = chatbot.db.authenticate_user(username, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            session['role'] = user['role']
            return redirect(url_for('chatbot_page'))
        else:
            return render_template('login.html', error='Invalid username or password')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        full_name = request.form.get('full_name')
        role = request.form.get('role', 'student')
        
        # Validation
        if not all([username, email, password, confirm_password, full_name]):
            return render_template('signup.html', error='Please fill all fields')
        
        if password != confirm_password:
            return render_template('signup.html', error='Passwords do not match')
        
        if len(password) < 6:
            return render_template('signup.html', error='Password must be at least 6 characters')
        
        # Create user
        success, message = chatbot.db.create_user(username, email, password, full_name, role)
        if success:
            return redirect(url_for('login', success='Account created successfully! Please login.'))
        else:
            return render_template('signup.html', error=message)
    
    return render_template('signup.html')

@app.route('/chatbot')
def chatbot_page():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('chatbot.html', user=session)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# API routes
@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        if 'user_id' not in session:
            return jsonify({'error': 'Unauthorized'}), 401
            
        data = request.get_json()
        user_message = data.get('message', '')
        session_id = data.get('session_id', 'default')
        
        if not user_message:
            return jsonify({'error': 'Empty message'}), 400
        
        # Get bot response
        bot_response = chatbot.get_response(user_message, session_id, session['user_id'])
        
        return jsonify({
            'response': bot_response,
            'session_id': session_id
        })
    
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/user/profile')
def get_user_profile():
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    user = chatbot.db.get_user_by_id(session['user_id'])
    return jsonify(user)

if __name__ == '__main__':
    # Create templates and static directories if they don't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    # Start browser opening in a separate thread
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    print("🚀 Starting College FAQ Chatbot with Authentication...")
    print("🌐 Server will be available at: http://127.0.0.1:5000")
    print("🔐 Authentication system enabled!")
    
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)
