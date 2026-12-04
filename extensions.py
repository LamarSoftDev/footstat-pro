import os
import google.generativeai as genai
from dotenv import load_dotenv
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# GEMINI CONFIGURATION FOR PROJECT
# 1. LOAD THE DOTENV FIRST
load_dotenv()

# 2. GET THE KEY FROM THE ENVIRONMENT
api_key = os.getenv("GEMINI_API_KEY")

# 3. CONFIGURE GOOGLE
if not api_key:
    print("❌ ERROR: GEMINI_API_KEY not found in environment!")
else:
    genai.configure(api_key=api_key)

model = genai.GenerativeModel("models/gemini-2.5-flash")

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev_secret_key")

# CONFIGURATION
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'mysql+mysqlconnector://root@localhost/footystat')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
