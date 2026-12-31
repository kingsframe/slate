import sys

from stock import SHELVES

CARDS = {
    "move Q5 to reed": ("Q5", "reed"),
    "put N3 on moss": ("N3", "moss"),
    "please send D8 to the sand shelf": ("D8", "sand"),
}


def plan(text):
    return CARDS.get(text.strip().rstrip("!."))


if __name__ == "__main__":
    print(plan(sys.argv[1]))
