from ext import app, db
from models import User, Book, Quiz, Quiz_QA
from os import path
import shutil
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date

# Folder where static content is located
UPLOAD_FOLDER = path.join(app.root_path, "static")
# Folder where user files are placed
DOWNLOAD_FOLDER = path.join(app.root_path, "downloads")

DISK_FOLDER = "/var/data"

shutil.copytree(UPLOAD_FOLDER, DISK_FOLDER+"/static", dirs_exist_ok=True)
shutil.copytree(DOWNLOAD_FOLDER, DISK_FOLDER+"/downloads", dirs_exist_ok=True)

# This file is used to fill the database with some default information

# Put default information into lists of dictionary. Each database entry will be list element
users = [{"username": "kato", "password": "Furina13", "birthday" : date(2010, 8, 9), "gender": "Female", "country": "Georgia",
          "profile_image": "katopfp.jpg", "rw_points" : 1000, "role" : "admin"},
         {"username": "lizi", "password": "Navia999", "birthday": date(2010, 6, 9), "gender": "Female", "country": "Georgia",
          "profile_image": "lizipfp.jpg", "rw_points": 100, "role": "user"}
         ]

books =[
    # {"name": "Pride and Prejudice", "author": "Jane Austen", "img": "pp.jpg", "price_in_rw" : 50, "pdf" : "Pride and Prejudice.pdf", "description": "A classic of English literature, written with incisive wit and superb character delineation, it follows Elizabeth Bennet, the daughter of a country gentleman, as she navigates social expectations, family pressures, and her shifting and initially misjudged relationship with the wealthy, reserved Fitzwilliam Darcy.",
    #      "questions" : "Who is Elizabeth Bennet’s closest sister?#Who proposes to Elizabeth first?#How does Mr. Darcy initially offend Elizabeth?#Who elopes with Mr. Wickham?#What is Mr. Bennet’s main concern?#Who is Lady Catherine de Bourgh?#Who is Mr. Bingley’s love interest?#Why does Charlotte marry Mr. Collins?#What estate does Mr. Darcy own?#Who does Elizabeth finally marry?",
    #      "answers" : "Lydia$Jane$Mary$Kitty#Mr. Darcy$Mr. Collins$Mr. Bingley$Colonel Fitzwilliam#He ignores her at a ball$He insults her family$He mocks her dancing$He proposes too soon#Jane$Lydia$Mary$Kitty#His daughters’ marriages$His estate’s finances$His health$His reputation#Darcy’s aunt$Elizabeth’s cousin$Lydia’s friend$Mr. Collins’ sister#Elizabeth$Jane$Lydia$Charlotte#Love$Financial security$Family pressure$Adventure#Longbourn$Netherfield$Pemberley$Rosings#Mr. Collins$Mr. Darcy$Mr. Bingley$Colonel Fitzwilliam",
    #      "correct_answers" : "2#2#1#2#1#1#2#2#3#2" }
]

with app.app_context():
    # db.drop_all()
    db.create_all()

    for user in users:
        new_user = User(
            username=user["username"],
            password=generate_password_hash(user["password"]),
            gender=user["gender"],
            country=user["country"],
            birthday=user["birthday"],
            profile_image=user["profile_image"],
            rw_points=user["rw_points"],
            role=user["role"],
            owned_books = "",
            user_rating= 0)

        db.session.add(new_user)
        db.session.commit()

    for book in books:
        new_book = Book(
            name=book["name"],
            author=book["author"],
            img=book["img"],
            price_in_rw=book["price_in_rw"],
            description=book["description"],
            pdf=book["pdf"],
            book_rating= 0)
        db.session.add(new_book)
        db.session.commit()


        questions = book["questions"].split("#")
        answers = book["answers"].split("#")
        correct_answers = book["correct_answers"].split("#")
        for i, q in enumerate(questions, start=0):
             new_quiz_QA = Quiz_QA(
                book_id=new_book.id,
                question=q,
                question_answers=answers[i],
                correct_answer=correct_answers[i]
            )
             db.session.add(new_quiz_QA)
             db.session.commit()







