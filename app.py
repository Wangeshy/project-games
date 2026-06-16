import os

from flask import Flask, render_template, request, jsonify, session

from GuessGame import GuessGame
from CurrencyRouletteGame import CurrencyGame
from memoryGame import MemoryGame
from score import add_score, get_score

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

GAMES = {1: "memory", 2: "guess", 3: "currency"}


@app.route("/")
def index():
    return render_template("index.html", score=get_score())


@app.route("/api/score")
def score():
    return jsonify({"score": get_score()})


@app.route("/api/new-game", methods=["POST"])
def new_game():
    data = request.get_json(silent=True) or {}
    game_type = data.get("game")
    difficulty = data.get("difficulty")

    if game_type not in GAMES or not isinstance(difficulty, int) or not (1 <= difficulty <= 5):
        return jsonify({"error": "Invalid game or difficulty."}), 400

    session["game"] = game_type
    session["difficulty"] = difficulty

    if game_type == 1:
        game = MemoryGame(difficulty)
        sequence = game.generate_sequence()
        session["sequence"] = sequence
        return jsonify({"sequence": sequence, "flash_ms": 700})

    if game_type == 2:
        game = GuessGame(difficulty)
        game.generate_number()
        session["secret_number"] = game.secret_number
        return jsonify({"message": f"Guess a number between 1 and {difficulty}."})

    if game_type == 3:
        game = CurrencyGame(difficulty)
        lower_bound, upper_bound = game.get_money_interval()
        session["lower_bound"] = lower_bound
        session["upper_bound"] = upper_bound
        return jsonify({
            "message": "Guess the value in ILS.",
            "lower_bound": round(lower_bound, 2),
            "upper_bound": round(upper_bound, 2),
        })


@app.route("/api/guess", methods=["POST"])
def guess():
    data = request.get_json(silent=True) or {}
    game_type = session.get("game")
    difficulty = session.get("difficulty")

    if game_type not in GAMES or difficulty is None:
        return jsonify({"error": "No game in progress. Start a new game first."}), 400

    if game_type == 1:
        user_sequence = data.get("sequence")
        won = user_sequence == session.get("sequence")
    elif game_type == 2:
        try:
            user_guess = int(data.get("guess"))
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid guess."}), 400
        secret_number = session.get("secret_number")
        if user_guess == secret_number:
            won = True
        else:
            hint = "higher" if user_guess < secret_number else "lower"
            return jsonify({"won": False, "hint": hint})
    else:
        try:
            user_guess = float(data.get("guess"))
        except (TypeError, ValueError):
            return jsonify({"error": "Invalid guess."}), 400
        won = session.get("lower_bound") <= user_guess <= session.get("upper_bound")

    new_total = add_score(difficulty) if won else get_score()
    return jsonify({"won": won, "score": new_total})


if __name__ == "__main__":
    app.run(debug=True)
