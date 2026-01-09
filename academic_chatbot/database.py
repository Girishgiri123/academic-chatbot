import mysql.connector
from mysql.connector import Error
import hashlib

class Database:
    def __init__(self):
        self.host = 'localhost'
        self.database = 'academic_chatbot'
        self.user = 'root'
        self.password = 'GIRISH'
        
    def get_connection(self):
        try:
            connection = mysql.connector.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password
            )
            return connection
        except Error as e:
            print(f"❌ Error connecting to MySQL: {e}")
            return None
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_user(self, username, email, password, full_name, role='student'):
        """Create new user account"""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                hashed_password = self.hash_password(password)
                sql = """
                INSERT INTO users (username, email, password, full_name, role) 
                VALUES (%s, %s, %s, %s, %s)
                """
                cursor.execute(sql, (username, email, hashed_password, full_name, role))
                connection.commit()
                return True, "User created successfully"
            except Error as e:
                if "Duplicate entry" in str(e):
                    if "username" in str(e):
                        return False, "Username already exists"
                    elif "email" in str(e):
                        return False, "Email already exists"
                return False, f"Error creating user: {e}"
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
        return False, "Database connection failed"
    
    def authenticate_user(self, username, password):
        """Authenticate user login"""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                hashed_password = self.hash_password(password)
                sql = "SELECT * FROM users WHERE username = %s AND password = %s AND is_active = TRUE"
                cursor.execute(sql, (username, hashed_password))
                user = cursor.fetchone()
                return user
            except Error as e:
                print(f"❌ Error authenticating user: {e}")
                return None
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
        return None
    
    def get_user_by_id(self, user_id):
        """Get user by ID"""
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                sql = "SELECT id, username, email, full_name, role FROM users WHERE id = %s"
                cursor.execute(sql, (user_id,))
                user = cursor.fetchone()
                return user
            except Error as e:
                print(f"❌ Error getting user: {e}")
                return None
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
        return None
    
    def search_faq(self, query):
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor(dictionary=True)
                sql = "SELECT * FROM faq WHERE question LIKE %s"
                search_term = f"%{query}%"
                cursor.execute(sql, (search_term,))
                results = cursor.fetchall()
                return results
            except Error as e:
                print(f"❌ Error searching FAQ: {e}")
                return []
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
        return []
    
    def save_chat(self, user_message, bot_response, session_id, user_id=None):
        connection = self.get_connection()
        if connection:
            try:
                cursor = connection.cursor()
                sql = """
                INSERT INTO chat_history (user_message, bot_response, session_id, user_id) 
                VALUES (%s, %s, %s, %s)
                """
                cursor.execute(sql, (user_message, bot_response, session_id, user_id))
                connection.commit()
                return True
            except Error as e:
                print(f"❌ Error saving chat: {e}")
                return False
            finally:
                if connection.is_connected():
                    cursor.close()
                    connection.close()
        return False
