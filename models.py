from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from ext import db, login_manager

# ach class in this file describes database table and its fields

# This database table holds user data. It stores information after user registration.
# Username and password are checked here during login
class User(db.Model, UserMixin):

    __tablename__ = "users"
    # Primary index
    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String, unique=True)
    password = db.Column(db.String)
    gender = db.Column(db.String)
    birthday = db.Column(db.Date)
    country = db.Column(db.String)
    # This fields holds image filename uploaded to the folder on the server
    profile_image = db.Column(db.String)
    # Current reward-point balance
    rw_points = db.Column(db.Integer)
    # User can be either normal or admin
    role = db.Column(db.String)
    # List of books ids owned by this user. Each book id is separated by "#"
    owned_books = db.Column(db.String)
    # Number reflecting user rating value. Increased when user passes a quiz and is used in top rating
    user_rating = db.Column(db.Integer)

# Function used to check password
    def check_password(self, unhashed_password):
        return check_password_hash(self.password, unhashed_password)

# This database table holds books data
class Book(db.Model):

    __tablename__ = "books"
    # Primary index
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String)
    author = db.Column(db.String)
    # Filename of book cover in upload folder
    img = db.Column(db.String)
    price_in_rw = db.Column(db.Integer)
    description = db.Column(db.String)
    # Filename of PDF file
    pdf = db.Column(db.String)
    #questions = db.Column(db.String)
    #answers = db.Column(db.String)
    #correct_answers = db.Column(db.String)
    book_rating = db.Column(db.Integer)

# This database table holds user answers during the quiz
# Used for score calculation when quiz ends
class Quiz(db.Model):

    __tablename__ = "quiz"
    # Primary index
    id = db.Column(db.Integer, primary_key=True)
    # Relates to entry in Users table
    user_id = db.Column(db.Integer)
    # Relates to entry in Books table
    book_id = db.Column(db.Integer)
    # Relates to entry in Quiz_QA table
    q_id = db.Column(db.Integer)
    # User's actual answer. Will be compared with correct answer from Quiz_QA
    user_answer = db.Column(db.Integer)

# This database table holds quiz data: questions and answers
# Each entry is a question with a set of answers and correct answer
class Quiz_QA(db.Model):

    __tablename__ = "quiz_QA"
    # Primary index
    id = db.Column(db.Integer, primary_key=True)
    # Relates to entry in Books table. Determined to which book this question belongs to
    book_id = db.Column(db.Integer)
    # Actual quiz content
    question = db.Column(db.String)
    question_answers = db.Column(db.String)
    correct_answer = db.Column(db.Integer)

# Load specific user data. Used for login
@login_manager.user_loader
def load_user (user_id):
    return User.query.get(user_id)
