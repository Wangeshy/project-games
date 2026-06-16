import os

SCORES_FILE_NAME = "Scores.txt"
POINTS_OF_WINNING = lambda difficulty: (difficulty * 3) + 5

def get_score():
    if not os.path.exists(SCORES_FILE_NAME):
        return 0
    with open(SCORES_FILE_NAME, "r") as file:
        try:
            return int(file.read())
        except ValueError:
            return 0

def add_score(difficulty):
    score = POINTS_OF_WINNING(difficulty)
    new_score = get_score() + score

    with open(SCORES_FILE_NAME, "w") as file:
        file.write(str(new_score))

    return new_score
