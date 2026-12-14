from pathlib import Path
import json

MENU = """>>>
    1. help <search text>
    2. report
    3. status <ticket id>
    4. commands
    5. exit"""

HERE = Path.cwd.parent.absolute()
FAQ_PATH = HERE / "faq.json"
FAQ_RESULT = json.load(FAQ_PATH)

def search_faq(search_text):
    query = " ".join(search_text).strip()
    for question in FAQ_RESULT:
        if question["question"].lower().strip() == query:
            return question["id"]
        for word in search_text:
            word = word.strip()
            if word in question["keywords"]:
                return question["id"]
    return
    

def create_ticket(title, description):
    pass


def get_ticket(ticket_id):
    pass
  
    
def main():
    while True:
        choice = input(MENU)
        match choice.lower().strip().split():
            case("help", *search_text):
                id = search_faq(search_text)
                if id is None:
                    print("There is no result, use `report` for reporting this issue")
            case("report", _):
                pass
            case("status", *ticket_id):
                pass
            case("commands"):
                pass
            case("exit"):
                print("Goodbye!!!")
                return
            case _:
                print("Invalid input, please try again.")
