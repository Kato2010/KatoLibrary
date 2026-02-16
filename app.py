from ext import app
from routes import home, login, logout, signup, edit_user, delete_user, book, quiz, add_book, edit_book, delete_book,buy_book, add_rw_points, downloads, profile

# Main part of the program
app.run(debug=True, host='0.0.0.0')
