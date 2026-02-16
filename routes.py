from flask import Flask, render_template, redirect, flash, request, send_from_directory
from flask_login import current_user, login_user, logout_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from os import path
import shutil
from ext import app, db
from forms import RegisterForm, EditUserForm, LoginForm, AddBookForm, EditBookForm, QuizForm, AddQuizForm, \
    AddQuestionForm, SearchForm
from models import User, Book, Quiz, Quiz_QA
import random


DISK_FOLDER = "/var/data"
# Folder where static content is located
UPLOAD_FOLDER = path.join(DISK_FOLDER, "static")
# Folder where user files are placed
DOWNLOAD_FOLDER = path.join(DISK_FOLDER, "downloads")


FULL_REWARD = 100
PARTIAL_REWARD = 50

# Flask route to form the site homepage
@app.route("/", methods=["GET", "POST"])
def home():
    # Get all the users from DB
    users = User.query.all()
    # Get all books from DB
    wignebi = Book.query.all()
    # Create book search form
    form = SearchForm()
    # if search button is pressed
    if form.validate_on_submit():
        # We search in book name, author and description fields only
        results = Book.query.filter( (Book.name.contains(form.search.data)) | (Book.author.contains(form.search.data)) | (Book.description.contains(form.search.data))).all()
        # Render template with search results
        return render_template("search.html", form=form, results=results)
    # Render homepage from index.html
    return render_template("index.html", users=users, books=wignebi, form=form)

# Flask route to login user using database
@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    # User pressed Login button
    if form.validate_on_submit():
        # Check if user exists in database
        user = User.query.filter(User.username == form.username.data).first()
        # if user does not exist
        if not user:
            flash("This account does not exist")
        # if user does exist
        if user and user.check_password(form.password.data):
            # If user logged in successfully
            login_user(user)
            # Redirect user to his/her profile page
            return redirect(f"/profile/{user.id}")
    # Render login page from login.html template
    return render_template("login.html", form=form)

# Flask route to log user off
@app.route("/logout")
def logout():
    logout_user()
    # Redirect to homepage after logout
    return redirect("/")

# Flask route for new user registration
@app.route("/signup", methods=["GET", "POST"])
def signup():
    form = RegisterForm()
    # When register button is pressed
    if form.validate_on_submit():
            # Put data from the form into database fields
            file = form.profile_image.data

            new_user = User(username=form.username.data,
                            password=generate_password_hash(form.password.data),
                            gender=form.gender.data,
                            birthday=form.birthday.data,
                            country=form.country.data,
                            profile_image=file.filename,
                            rw_points=100,
                            role="user",
                            owned_books="",
                            user_rating=0)
            # Add new user to the database table
            db.session.add(new_user)
            db.session.commit()

            # Upload user image to server
            file.save(path.join(UPLOAD_FOLDER, file.filename))
            # Force newly registered user to log in
            return redirect("/login")

    # Render new user registration form
    return render_template("signup.html", form=form)

# Flask route for modifying user information
@app.route("/edit_user/<int:user_id>", methods=["GET", "POST"])
@login_required
def edit_user(user_id):
    # Get user information from database
    user = User.query.get(user_id)
    # Create form object with values from database
    form = EditUserForm(gender=user.gender,
                        birthday=user.birthday,
                        country=user.country,
                        profile_image=user.profile_image)
    # When Edit button is pressed
    form.errors.clear()
    if form.validate_on_submit():
        # Put data from the form into database fields
        file = form.profile_image.data

        user.password = generate_password_hash(form.password.data)
        user.gender = form.gender.data
        user.birthday = form.birthday.data
        user.country = form.country.data
        user.profile_image = file.filename
        # Store modified data into the database table
        db.session.commit()
        # Upload file to the folder on the server
        file.save(path.join(UPLOAD_FOLDER, file.filename))
        # Redirect user to its profile reflecting modified data
        return redirect(f"/profile/{user.id}")
    # Render form to edit user information
    return render_template("edit_user.html", form=form)

# Flask route to delete user. Using this route user can remove his/her account.
# Using this route admin user can delete any user from database
@app.route("/delete_user/<int:user_id>")
@login_required
def delete_user(user_id):
    # Get User entry from database table using id
    user = User.query.get(user_id)
    # Delete user entry from database table
    db.session.delete(user)
    db.session.commit()

    if user_id == current_user.id:
        # In case user removes his/her account
        # Logout and redirect to homepage
        logout_user()
        return redirect("/")
    else:
        # In case admin user removes some other user's account
        return redirect("/profile/"+str(current_user.id))

# Flask route to display book information from database
@app.route("/books/<int:book_id>")
def book(book_id):
    # Get book information from database using its id
    wigni = Book.query.get(book_id)
    # Different set of buttons shown for admin user, normal user and not logged in user.
    if current_user.is_authenticated:
        # Owned books is a string that contains a list of owned book ids separated by "#". So, I need to split it to convert to actual list.
        owned = current_user.owned_books.split("#")
        # Checks Quiz database table to any entries for this user and current book id.
        # Quiz table is used to store actual quiz question/answer information. So if there are any entries for this book and user then user already tried the quiz
        # This is used to check if user is eligible to pass quiz.
        # The rule is the following:
        # If user owns the book and has not passed quiz yet, or failed quiz he/she is eligible to take a quiz
        # If user successfully passed quiz and got non-zero reward-points he/she is not eligible to pass quiz anymore
        old_quiz = Quiz.query.filter(Quiz.user_id == current_user.id, Quiz.book_id == wigni.id).all()

        if str(book_id) in owned :
            book_owned = True

        else:
            book_owned = False

        if not len(old_quiz)==5 and str(book_id) in owned :
            quiz_passed = False

        else:
            quiz_passed = True
        # Render book_info.html for logged in user
        return render_template("book_info.html", informacia=wigni, quiz_passed=quiz_passed, book_owned=book_owned)
    else:
        # Show template with parameters for users not logged in. This is checked by jinja inside book_info.html
        return render_template("book_info.html", informacia=wigni, quiz_passed=False, book_owned=True)

# Flask route to display one random question for book book_id
# Here q_id is the order of question in the quiz and not index in Quiz_QA database table
@app.route("/quiz/<int:book_id>/<int:q_id>", methods=["GET", "POST"])
@login_required
def quiz(book_id, q_id):

# Initialize quiz score
    score = 0
# Load book information for book_id from database
    wigni = Book.query.get(book_id)

# This part of code is used to avoid duplicate questions when choosing random questions from Quiz_QA table
# This list will hold only Quiz_QA table ids already used in this quiz.
# In the beginning it is empty
    used_questions = []
# Loads all the questions for this book used already in this quiz
# They are stored in Quiz database table (not the same as Quiz_QA)
    quiz_check = Quiz.query.filter(Quiz.user_id == current_user.id, Quiz.book_id == wigni.id).all()
# Fill used_questions list with ids of questions already used (present in Quiz table)
    for q in quiz_check:
        used_questions.append(q.q_id)

# Get all the questions for this book from Quiz_QA database table
    quiz_db = Quiz_QA.query.filter(Quiz_QA.book_id == wigni.id).all()
# This list will hold only Quiz_QA table entries already used in this quiz.
    quiz_questions_not_used = []
# Fill quiz_questions_not_used list with Quiz_QA table entries not already used
# Their ids should not be present in used_questions list
    for quiz_entry in quiz_db:
        if not (quiz_entry.id in used_questions):
            quiz_questions_not_used.append(quiz_entry)
# Choose random question from quiz_questions_not_used list
    if len(quiz_questions_not_used):
        random_id = random.randint(0, len(quiz_questions_not_used) - 1)
        random_quiz_question = quiz_questions_not_used[random_id]
    else:
        # We should not get here.
        random_quiz_question = quiz_db[0]
        # But if we do, this will cause to finish the quiz
        q_id = 5

    form = QuizForm(random=random_quiz_question.id)
# In Quiz Next/Finish button is pressed
    if form.validate_on_submit():
        # Store user answer into Quiz table
        new_quiz = Quiz(user_id= current_user.id,
                        book_id=book_id,
                        q_id=form.random.data,
                        user_answer=form.answer.data)

        db.session.add(new_quiz)
        db.session.commit()
# Go to the next question or finish quiz, if 5 questions already done
        return redirect(f"/quiz/{wigni.id}/{q_id + 1}")

# Do we need to finish quiz?
    if q_id <= 4:
        # There are more questions to go. move to the next question
        if q_id == 0:
            # if we just started the quiz, we need to initialize score and remove garbage from Quiz table
            # Garbage in Quiz table may be found if user left quiz unfinished
            score = 0
            old_results = Quiz.query.filter( Quiz.user_id == current_user.id, Quiz.book_id == wigni.id).all()
            for old_result in old_results:
                db.session.delete(old_result)
            db.session.commit()
        # We store question answers as a list in a string separated by "$"
        # So we need to split and then enumerate to get answer id (1-4)
        # Then we put answers into form
        for answer_id, answer in enumerate(random_quiz_question.question_answers.split("$")):
            form.answer.choices.append((answer_id+1, answer))
        if q_id >= 4:
            # This is the last question next button click will finish the quiz.
            # So we change button label to show this
            form.submit.label.text = "finish"
        # Render quiz question
        return render_template("quiz.html", informacia=wigni, question=random_quiz_question.question, answers=random_quiz_question.question_answers.split("$"), q_id=q_id + 1, form=form)
    else:
        # There are no more questions to go. We need to calculate score and finish the quiz.
        result = Quiz.query.filter( Quiz.user_id == current_user.id, Quiz.book_id == wigni.id).all()
        if result:
            # Now we will check each user answer and compare with correct answer from Quiz_QA table
            for entry in result:
                # If answer was correct, increase the score
                if entry.user_answer == Quiz_QA.query.filter(Quiz_QA.id == entry.q_id).first().correct_answer:
                    score += 1
            user = User.query.get(current_user.id)
            rw_add = 0
            # If user answered correctly 3 - 4 questions, he/she will get 25 reward points
            if score == 3 or score == 4:
                rw_add = PARTIAL_REWARD
                user.rw_points = user.rw_points + rw_add
            # If user answered correctly all 5 questions, he/she will get 50 reward points
            elif score == 5:
                rw_add = FULL_REWARD
                user.rw_points = user.rw_points + rw_add
            elif score < 3:
                # Otherwise, sorry, but no reward.
                old_results = Quiz.query.filter(Quiz.user_id == current_user.id, Quiz.book_id == wigni.id).all()
                # Quiz is not passed, so we need to clear data for this quiz from Quiz table
                # So that it will not revent user to re-take the quiz
                for old_result in old_results:
                    db.session.delete(old_result)
                db.session.commit()
            # Add score value to the user rating and store into the database
            user.user_rating += score
            db.session.commit()
            # Render quiz results page
            return render_template("finish.html", form=form, score=score, rw_add=rw_add)

# Flask route to add book. Available to admin user only
@app.route("/add_book", methods=["GET", "POST"])
@login_required
def add_book():
    # Check if user is admin
    if current_user.role == "admin":
        form = AddBookForm()
        # Any of the form submit buttons is pressed
        if form.validate_on_submit():
            # Put form data into table entry
            file = form.book_image.data
            pdf = form.book_pdf.data

            new_book = Book(name=form.book_name.data,
                            author=form.book_author.data,
                            description=form.book_description.data,
                            price_in_rw=form.book_price_in_rw.data,
                            img=file.filename,
                            pdf=pdf.filename,
                            book_rating=0)
            # Store table entry into the database
            db.session.add(new_book)
            db.session.commit()
            # Put data from the form quiz Fieldlist into Quiz_QA entry
            # We need to loop because number of questions may be any
            for quiz_q in form.add_quiz:
                answer_list = ""
                answer_list += quiz_q.book_answer1.data + "$" + \
                               quiz_q.book_answer2.data + "$" + \
                               quiz_q.book_answer3.data + "$" + \
                               quiz_q.book_answer4.data
                new_quiz_question = Quiz_QA(book_id=new_book.id,
                                            question=quiz_q.book_question.data,
                                            question_answers=answer_list,
                                            correct_answer=quiz_q.correct_answer.data)
                # Store quiz question into Quiz_QA database table
                db.session.add(new_quiz_question)
                db.session.commit()
            # Upload book cover and PDF to folders on server
            file.save(path.join(UPLOAD_FOLDER, file.filename))
            pdf.save(path.join(DOWNLOAD_FOLDER, pdf.filename))

            if form.submit_create.data:
            # If user pressed Create button, everything is done and we redirect to book information page we just created
                return redirect(f"/books/{new_book.id}")
            # If user pressed Add Question button, we need to open the add_question form and pass book id to it
            if form.add_quiz.data:
                return redirect(f"/add_question/{new_book.id}")
        # Render Add Book page
        return render_template("add_book.html", form=form)

    else:
        # User is not admin. Will just throw him/her to homepage.
        return redirect("/")

# Flask route to add quiz question.
# It is used in add_book and edit_book routes to add another question to book quiz
@app.route("/add_question/<int:book_id>", methods=["GET", "POST"])
@login_required
def add_question(book_id):
    if current_user.role == "admin":
        form = AddQuestionForm()
        # User presses Add button
        if form.validate_on_submit():
            # Put answers into single string separated by "$" to be stored in database table field
            answer_list = ""
            answer_list += form.quiz_answer1.data + "$" + \
                           form.quiz_answer2.data + "$" + \
                           form.quiz_answer3.data + "$" + \
                           form.quiz_answer4.data
            # Create Quiz_QA table entry from form data and store it in the database
            add_quiz_question = Quiz_QA(book_id=book_id,
                                        question=form.quiz_question.data,
                                        question_answers=answer_list,
                                        correct_answer=form.correct_answer.data)

            db.session.add(add_quiz_question)
            db.session.commit()

            if form.submit_done.data:
                # If user presses Done button, after storing data redirect to the book_info.html
                 return redirect(f"/books/{book_id}")
            if form.submit_add_quiz.data:
                # If user presses Add Question button, after storing data redirect to another add question form
                return redirect(f"/add_question/{book_id}")
        # Render Add Question form page
        return render_template("add_question.html", form=form)
    else:
        # User is not admin. Will just throw him/her to homepage.
        return redirect("/")

# Flask route to edit book data
# Available to admin user only
@app.route("/edit_book/<int:book_id>", methods=["GET", "POST"])
@login_required
def edit_book(book_id):
    # Retrieve existing book data from database
    wigni = Book.query.get(book_id)
    # Check if current user is admin user
    if current_user.role == "admin":
        # Create form and subform objects
        form = EditBookForm(book_name=wigni.name,
                            book_author=wigni.author,
                            book_description=wigni.description,
                            book_price_in_rw=wigni.price_in_rw,
                            book_image=wigni.img,
                            book_pdf=wigni.pdf)
        q_form = AddQuizForm()
        # IMPORTANT: Filling AddQuiz Fieldlist with entries using append_entry() needs to be done only during GET method
        # Otherwise, this is repeated with POST and we get duplicate entries, that are restoring original values in database
        if request.method == "GET":
            quiz_db = Quiz_QA.query.filter(Quiz_QA.book_id == book_id).all()
            # Put Quiz Questions data into the form as FormFields
            for quiz_q in quiz_db:
                q_form.book_question = quiz_q.question
                answers = quiz_q.question_answers.split("$")
                q_form.book_answer1 = answers[0]
                q_form.book_answer2 = answers[1]
                q_form.book_answer3 = answers[2]
                q_form.book_answer4 = answers[3]
                q_form.correct_answer = quiz_q.correct_answer
                q_form.book_q_id = quiz_q.id
                form.add_quiz.append_entry(q_form)
        # User pressed any of submit buttons
        if form.validate_on_submit():
            # Put data from form into Books table entry object
            file = form.book_image.data
            pdf = form.book_pdf.data

            wigni.name = form.book_name.data
            wigni.author = form.book_author.data
            wigni.description = form.book_description.data
            wigni.price_in_rw = form.book_price_in_rw.data
            wigni.img = file.filename
            wigni.pdf = pdf.filename
            # Store Books table entry into database
            db.session.commit()
            # Put all Quiz question from FormFields into Quiz_QA table and store into database
            for form_quiz_q in form.add_quiz:
                q_to_update = Quiz_QA.query.get(form_quiz_q.book_q_id.data)
                if q_to_update.question != form_quiz_q.book_question.data:
                    q_to_update.question = form_quiz_q.book_question.data
                if  (q_to_update.question_answers.split("$")[0] != form_quiz_q.book_answer1.data) or \
                    (q_to_update.question_answers.split("$")[1] != form_quiz_q.book_answer2.data) or \
                    (q_to_update.question_answers.split("$")[2] != form_quiz_q.book_answer3.data) or \
                    (q_to_update.question_answers.split("$")[3] != form_quiz_q.book_answer4.data):
                    answer_list = ""
                    answer_list += form_quiz_q.book_answer1.data + "$" + \
                                   form_quiz_q.book_answer2.data + "$" + \
                                   form_quiz_q.book_answer3.data + "$" + \
                                   form_quiz_q.book_answer4.data
                    q_to_update.question_answers = answer_list
                if q_to_update.correct_answer != form_quiz_q.correct_answer.data:
                    q_to_update.correct_answer = form_quiz_q.correct_answer.data
                db.session.commit()
            # Upload Cover and PDF files to folders
            file.save(path.join(UPLOAD_FOLDER, file.filename))
            pdf.save(path.join(DOWNLOAD_FOLDER, pdf.filename))

            if form.submit_save.data:
                # If user presses Save button, after storing data redirect to the book_info.html reflecting changed data
                return redirect(f"/books/{book_id}")

            if form.submit_add_quiz.data:
                # If user presses Add Question button, after storing data redirect to another add question form
                return redirect(f"/add_question/{book_id}")

        return render_template("edit_book.html", id=book_id, form=form)
    else:
        # User is not admin. Will just throw him/her to book info page.
        return redirect(f"/books/{book.id}")

# Flask route to remove book entry
# Available to admin user only
@app.route("/delete_book/<int:book_id>")
@login_required
def delete_book(book_id):
    # Check if current user is admin user
    if current_user.role == "admin":
        # Get book entry from database using book id
        wigni = Book.query.get(book_id)
        # Delete entry from database
        db.session.delete(wigni)
        # Find all the entries in Quiz_QA table corresponding to the same book id
        q_list = Quiz_QA.query.filter(Quiz_QA.book_id == wigni.id).all()
        # Remove all these entries from database as well
        for q in q_list:
            db.session.delete(q)
        db.session.commit()
        # Force user to Log out
        logout_user()
    # In all cases redirect to homepage. In case of non-admin users no changes to database will be made
    return redirect("/")

# Flask route to acquire a book for reward points
@app.route("/buy_book/<int:book_id>")
@login_required
def buy_book(book_id):
    # Get book entry from database using book id
    wigni = Book.query.get(book_id)
    # Get user entry from database for current user
    # Needed to check and modify user's reward-point balance
    user = User.query.get(current_user.id)
    if user.rw_points >= wigni.price_in_rw:
        user.rw_points = user.rw_points - wigni.price_in_rw
        # Increase Book rating
        wigni.book_rating += 1
        # Add book id to the "#" separated list on book ids owned by current user
        if user.owned_books:
            user.owned_books += "#" + str(book_id)
        else:
            user.owned_books+= str(book_id)
        db.session.commit()
    else:
        # User does not have enough reward points to get this book
        flash("Error: You don't have enough reward points!", "alert-danger")
    # Return user to book information page
    return redirect(f"/books/{book_id}")

# Flask route to add reward points
# Available to admin user only
# Used for test purposes only!!!
@app.route("/add_rw_points")
@login_required
def add_rw_points():
    # Check if current user is admin user
    if current_user.role == "admin":
        user = User.query.get(current_user.id)
        user.rw_points = user.rw_points + 100
        db.session.commit()
    # Return user to where he/she came from
    return redirect(request.referrer)

# Flask route to download book PDF file
@app.route("/downloads/<int:book_id>")
@login_required
def downloads(book_id):
    wigni = Book.query.get(book_id)
    owned = current_user.owned_books.split("#")
    if current_user.is_authenticated:
        # This book should be owned by current user
        # Admin user has access to PDFs of all books
        # for testing purposes only!!!
        if str(book_id) in owned or current_user.role == "admin":
            return send_from_directory(DISK_FOLDER+"/downloads/", wigni.pdf, as_attachment=True)

# Flask route to display current user information stored in database table
@app.route("/profile/<int:user_id>")
@login_required
def profile(user_id):
    # Get user entry by user id from database table
    user = User.query.get(user_id)
    # Render profile page based on data received from database
    return render_template("profile.html", userinfo=user)

# Flask route used to simply display "about us" page.
@app.route("/about_us")
def about_us(): return render_template("about_us.html")

# Flask route to generate top 5 books by rating
@app.route("/top_books")
def top_books():
    all_books = Book.query.all()
    all_books_top_N = sorted(all_books, key=lambda book: book.book_rating, reverse=True)
    return render_template("top_books.html", top_N = all_books_top_N[:5])

# Flask route to generate top 5 users by rating
@app.route("/top_users")
def top_users():
    # Get all users data from database table
    all_users = User.query.all()
    all_users_top_N = sorted(all_users, key=lambda user: user.user_rating, reverse=True)
    return render_template("top_users.html", top_N = all_users_top_N[:5])

# Flask route used to show user list with Delete buttons. Available only for admin user.
@app.route("/all_users")
@login_required
def all_users():
    # Get all users data from database table
    all_users_list = User.query.all()
    return render_template("all_users.html", all_users=all_users_list)


