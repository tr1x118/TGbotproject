import os
from dotenv import load_dotenv
import telebot
from telebot import types
import requests


load_dotenv()
TOKEN = os.getenv("TOKEN")
MOVIE_API = os.getenv("MOVIE_API")
bot = telebot.TeleBot(TOKEN)


@bot.message_handler(commands=['start'])
def start(message):
    bot.send_message(message.chat.id, "Hello there!I`ll help you with movies")
    bot.send_message(message.chat.id, send_keyboard(message))

def send_keyboard(message):
   markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
   btn1 = types.KeyboardButton("Search for a movie")
   markup.row(btn1)
   bot.send_message(message.chat.id, "Lets search for a movie!", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text == "Search for a movie")
def search_movie(message):
    bot.send_message(message.chat.id, "Please enter the name of the movie:")
    bot.register_next_step_handler(message, process_movie_search)

def process_movie_search(message):

    if message.text in ("Back", "Search for a movie", "Watchlist", "start"):
        bot.process_new_messages([message])
        return
    
    movie_name = message.text
    response = requests.get(f"https://api.themoviedb.org/3/search/movie?api_key={MOVIE_API}&query={movie_name}")

    if response.status_code == 200:
        data = response.json()
        if data['results']:
           movie = data['results'][0]
           title = movie['title']
           overview = movie['overview']
           poster_path = movie['poster_path']
           year = movie['release_date'][:4] if movie['release_date'] else "N/A"
           if poster_path:
               poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
               bot.send_photo(message.chat.id, poster_url, caption=f"Title: {title} ({year})\n\nOverview: {overview}")
        else:
            bot.send_message(message.chat.id, "No results found.")
    else:
        bot.send_message(message.chat.id, "Server error.")

    if message.text != "Back" and message.text != "Search for a movie" and message.text != "Watchlist" and message.text != "start":
        bot.register_next_step_handler(message, process_movie_search)
if __name__ == "__main__":
    print("Bot is running...")
    bot.polling(none_stop=True)
