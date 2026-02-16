from flask_wtf import FlaskForm, Form
from flask_wtf.file import FileField, FileAllowed, FileRequired, FileSize
from wtforms.fields import StringField, PasswordField, DateField, RadioField, SelectField, SubmitField, TextAreaField, IntegerField, HiddenField, FieldList, FormField
from wtforms.validators import DataRequired, length, equal_to, NumberRange
from wtforms import ValidationError
from models import User

countries_list = [
    "Afghanistan",
    "Albania",
    "Algeria",
    "Andorra",
    "Angola",
    "Antigua and Barbuda",
    "Argentina",
    "Armenia",
    "Australia",
    "Austria",
    "Azerbaijan",
    "Bahamas",
    "Bahrain",
    "Bangladesh",
    "Barbados",
    "Belarus",
    "Belgium",
    "Belize",
    "Benin",
    "Bhutan",
    "Bolivia (Plurinational State of)",
    "Bosnia and Herzegovina",
    "Botswana",
    "Brazil",
    "Brunei Darussalam",
    "Bulgaria",
    "Burkina Faso",
    "Burundi",
    "Cabo Verde",
    "Cambodia",
    "Cameroon",
    "Canada",
    "Central African Republic",
    "Chad",
    "Chile",
    "China",
    "Colombia",
    "Comoros",
    "Congo",
    "Cook Islands",
    "Costa Rica",
    "Côte d'Ivoire",
    "Croatia",
    "Cuba",
    "Cyprus",
    "Czechia",
    "Democratic People's Republic of Korea",
    "Democratic Republic of the Congo",
    "Denmark",
    "Djibouti",
    "Dominica",
    "Dominican Republic",
    "Ecuador",
    "Egypt",
    "El Salvador",
    "Equatorial Guinea",
    "Eritrea",
    "Estonia",
    "Eswatini",
    "Ethiopia",
    "Fiji",
    "Finland",
    "France",
    "Gabon",
    "Gambia",
    "Georgia",
    "Germany",
    "Ghana",
    "Greece",
    "Grenada",
    "Guatemala",
    "Guinea",
    "Guinea-Bissau",
    "Guyana",
    "Haiti",
    "Honduras",
    "Hungary",
    "Iceland",
    "India",
    "Indonesia",
    "Iran (Islamic Republic of)",
    "Iraq",
    "Ireland",
    "Israel",
    "Italy",
    "Jamaica",
    "Japan",
    "Jordan",
    "Kazakhstan",
    "Kenya",
    "Kiribati",
    "Kuwait",
    "Kyrgyzstan",
    "Lao People's Democratic Republic",
    "Latvia",
    "Lebanon",
    "Lesotho",
    "Liberia",
    "Libya",
    "Lithuania",
    "Luxembourg",
    "Madagascar",
    "Malawi",
    "Malaysia",
    "Maldives",
    "Mali",
    "Malta",
    "Marshall Islands",
    "Mauritania",
    "Mauritius",
    "Mexico",
    "Micronesia (Federated States of)",
    "Monaco",
    "Mongolia",
    "Montenegro",
    "Morocco",
    "Mozambique",
    "Myanmar",
    "Namibia",
    "Nauru",
    "Nepal",
    "Netherlands",
    "New Zealand",
    "Nicaragua",
    "Niger",
    "Nigeria",
    "Niue",
    "North Macedonia",
    "Norway",
    "Oman",
    "Pakistan",
    "Palau",
    "Panama",
    "Papua New Guinea",
    "Paraguay",
    "Peru",
    "Philippines",
    "Poland",
    "Portugal",
    "Qatar",
    "Republic of Korea",
    "Republic of Moldova",
    "Romania",
    "Russian Federation",
    "Rwanda",
    "Saint Kitts and Nevis",
    "Saint Lucia",
    "Saint Vincent and the Grenadines",
    "Samoa",
    "San Marino",
    "Sao Tome and Principe",
    "Saudi Arabia",
    "Senegal",
    "Serbia",
    "Seychelles",
    "Sierra Leone",
    "Singapore",
    "Slovakia",
    "Slovenia",
    "Solomon Islands",
    "Somalia",
    "South Africa",
    "South Sudan",
    "Spain",
    "Sri Lanka",
    "Sudan",
    "Suriname",
    "Sweden",
    "Switzerland",
    "Syrian Arab Republic",
    "Tajikistan",
    "Thailand",
    "Timor-Leste",
    "Togo",
    "Tonga",
    "Trinidad and Tobago",
    "Tunisia",
    "Türkiye",
    "Turkmenistan",
    "Tuvalu",
    "Uganda",
    "Ukraine",
    "United Arab Emirates",
    "United Kingdom of Great Britain and Northern Ireland",
    "United Republic of Tanzania",
    "United States of America",
    "Uruguay",
    "Uzbekistan",
    "Vanuatu",
    "Venezuela (Bolivarian Republic of)",
    "Viet Nam",
    "Yemen",
    "Zambia",
    "Zimbabwe"]

def validate_username(form, field):
    if User.query.filter(User.username == form.username.data).first():
        raise ValidationError('Error: Username already in use.')

# creates form for registration page
class RegisterForm(FlaskForm):
    username = StringField("Enter your username", validators=[DataRequired(), validate_username])
    password = PasswordField("Enter password", validators=[DataRequired(), length(min=8, max=20)])
    repeat_password = PasswordField("Repeat password", validators=[DataRequired(), equal_to("password", message="Passwords do not match")])
    birthday = DateField("Enter your birthday", validators=[DataRequired()])
    gender = RadioField("Choose gender", choices=["Male", "Female", "Non-Binary"], validators=[DataRequired()])
    country = SelectField("Choose country", choices=countries_list, validators=[DataRequired()])
    profile_image = FileField("Upload profile picture", validators=[FileSize(1024 * 1024), FileRequired(), FileAllowed(["jpg", "png", "jpeg"])])

    submit = SubmitField("Sign Up")



# creates form for Edit User page
class EditUserForm(FlaskForm):
    password = PasswordField("Enter new password", validators=[DataRequired(), length(min=8, max=20, message='Password must be between 8 and 25 characters long.')])
    repeat_password = PasswordField("Repeat new password", validators=[DataRequired(), equal_to("password", message="Passwords do not match")])
    birthday = DateField("Enter your birthday", validators=[DataRequired()])
    gender = RadioField("Choose gender", choices=["Male", "Female", "Non-Binary"], validators=[DataRequired()])
    country = SelectField("Choose country", choices=countries_list, validators=[DataRequired()])
    profile_image = FileField("Upload profile picture", validators=[FileSize(1024 * 1024), FileRequired(), FileAllowed(["jpg", "png", "jpeg"])])

    submit = SubmitField("Save")

# creates form for Login page
class LoginForm(FlaskForm):
    username = StringField("Enter your username", validators=[DataRequired()])
    password = PasswordField("Enter password", validators=[DataRequired(), length(min=8, max=20)])

    submit = SubmitField("Login")

# creates form of Add Quiz which is used in Add Book page
class AddQuizForm(Form):
    book_q_id = HiddenField()
    book_question = TextAreaField("Enter first question", validators=[DataRequired()])
    book_answer1 = TextAreaField("Enter first answer option", validators=[DataRequired()])
    book_answer2 = TextAreaField("Enter second answer option", validators=[DataRequired()])
    book_answer3 = TextAreaField("Enter third answer option", validators=[DataRequired()])
    book_answer4 = TextAreaField("Enter fourth answer option", validators=[DataRequired()])
    correct_answer = SelectField("Choose correct answer", choices=["1", "2", "3", "4"], validators=[DataRequired()])

# creates form for Add Quiz Question page
class AddQuestionForm(FlaskForm):
    quiz_question = TextAreaField("Enter question", validators=[DataRequired()])
    quiz_answer1 = TextAreaField("Enter first answer option", validators=[DataRequired()])
    quiz_answer2 = TextAreaField("Enter second answer option", validators=[DataRequired()])
    quiz_answer3 = TextAreaField("Enter third answer option", validators=[DataRequired()])
    quiz_answer4 = TextAreaField("Enter fourth answer option", validators=[DataRequired()])
    correct_answer = SelectField("Choose correct answer", choices=["1", "2", "3", "4"], validators=[DataRequired()])

    submit_done = SubmitField("Done")
    submit_add_quiz = SubmitField("Add")

# created form for Add Book page
class AddBookForm(FlaskForm):
    book_name = StringField("Enter name of a book", validators=[DataRequired()])
    book_author = StringField("Enter author of the book", validators=[DataRequired()])
    book_description = TextAreaField("Enter description of a book", validators=[DataRequired()])
    book_price_in_rw = IntegerField("Enter price of a book in reward points", validators=[DataRequired(), NumberRange(min=0)])
    book_image = FileField("Upload picture of a book", validators=[FileSize(1024 * 1024), FileRequired(), FileAllowed(["jpg", "png", "jpeg"])])
    book_pdf = FileField("Upload PDF of a book", validators=[FileSize(1024 * 1024 * 10), FileRequired(), FileAllowed(["pdf"])])

    add_quiz = FieldList(FormField(AddQuizForm), min_entries=5)

    submit_create = SubmitField("create")
    submit_add_quiz = SubmitField("create and add quiz question")

# creates form for Edit Book page
class EditBookForm(FlaskForm):
    book_name = StringField("Enter name of a book", validators=[DataRequired()])
    book_author = StringField("Enter author of the book", validators=[DataRequired()])
    book_description = TextAreaField("Enter description of a book", validators=[DataRequired()])
    book_price_in_rw = IntegerField("Enter price of a book in reward points", validators=[DataRequired(), NumberRange(min=0)])
    book_image = FileField("Upload picture of a book", validators=[FileSize(1024 * 1024), FileRequired(), FileAllowed(["jpg", "png", "jpeg"])])
    book_pdf = FileField("Upload PDF of a book", validators=[FileSize(1024 * 1024 * 10), FileRequired(), FileAllowed(["pdf"])])

    add_quiz = FieldList(FormField(AddQuizForm), min_entries=0)

    submit_add_quiz = SubmitField("Add")
    submit_save = SubmitField("Save")

# creates form for Quiz
class QuizForm(FlaskForm):
    answer = RadioField("quiz_answers", choices=[], validators=[DataRequired()], validate_choice=False)
    random = HiddenField()
    submit = SubmitField("next")

# creates form for a Search bar
class SearchForm(FlaskForm):
    search = StringField("Search", validators=[DataRequired()])
    submit = SubmitField("Search")




