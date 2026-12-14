import json
from pathlib import Path

MENU = """>>>
    1. help <search text>
    2. report
    3. status <ticket id>
    4. commands
    5. exit"""

HERE = Path.cwd.parent.absolute()
FAQ_PATH = HERE / "faq.json"
TICKET_PATH = HERE / "ticket.json"


def search_faq(search_text):
    query = " ".join(search_text).strip()

    with FAQ_PATH.open("r", encoding="utf_8") as f:
        FAQ_RESULT = json.load(f)

    for question in FAQ_RESULT:
        if question["question"].lower().strip() == query:
            return question["id"]
        for word in search_text:
            word = word.strip()
            if word in question["keywords"]:
                return question["id"]
    return


def create_ticket(title, description):
    if not TICKET_PATH.exists() or TICKET_PATH.stat().st_size == 0:
        tickets = []
    else:
        with TICKET_PATH.open("r", encoding="utf-8") as f:
            tickets = json.load(f)
    ticket = {
        "id": max((t["id"] for t in tickets), default=0) + 1,
        "title": title,
        "description": description,
        "status": "Open",
    }

    tickets.append(ticket)

    with TICKET_PATH.open("w", encoding="utf-8") as f:
        json.dump(tickets, f, indent=4, ensure_ascii=False)

    return f"Ticket #{ticket['id']} created successfully!"


def get_ticket(ticket_id):
    with TICKET_PATH.open("r", encoding="utf_8") as f:
        result = json.load(f)
    for t in result:
        if t["id"] == ticket_id:
            return t["title"], t["description"], t["status"]
    return


def main():
    while True:
        choice = input(MENU)
        match choice.lower().strip().split():
            case ("help", *search_text):
                search_id = search_faq(search_text)
                if search_id is None:
                    print("There is no result, use `report` for reporting this issue")

            case ("report", _):
                title = input("Enter the title of the issue: ")
                description = input("Enter the description of the issue: ")
                while not title.strip():
                    title = input("Enter the title of the issue: ")
                while not description():
                    description = input("Enter the description of the issue: ")
                print(create_ticket(title, description))

            case ("status", ticket_id):
                ticket_info = get_ticket(ticket_id)
                if ticket_info is None:
                    print("Invalid input, please try again")
                else:
                    print(
                        f"Title: {ticket_info[0]}\nDescription: {ticket_info[1]}\nStatus: {ticket_info[2]}"
                    )
            case "commands":
                pass
            case "exit":
                print("Goodbye!!!")
                return
            case _:
                print("Invalid input, please try again.")


