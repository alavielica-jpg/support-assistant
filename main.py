import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
FAQ_PATH = BASE_DIR / "faq.json"
TICKETS_PATH = BASE_DIR / "tickets.json"

MENU = """
Commands:
  help <search text>
  report
  status <ticket id>
  commands
  exit
"""


def load_json(path):
    """Read and return JSON data from a file."""
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_json(path, data):
    """Write JSON data to a file."""
    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def validate_data_files():
    """Check that required JSON files exist and contain arrays."""
    if not FAQ_PATH.exists():
        raise FileNotFoundError(f"Required file not found: {FAQ_PATH.name}")

    faq_items = load_json(FAQ_PATH)
    if not isinstance(faq_items, list):
        raise ValueError("faq.json must contain a JSON array.")

    if TICKETS_PATH.exists():
        tickets = load_json(TICKETS_PATH)
        if not isinstance(tickets, list):
            raise ValueError("tickets.json must contain a JSON array.")


def search_faq(search_text):
    """Return all FAQ entries containing the complete search phrase."""
    query = search_text.strip().casefold()

    if not query:
        return []

    faq_items = load_json(FAQ_PATH)
    matches = []

    for item in faq_items:
        question_matches = query in item["question"].casefold()
        keyword_matches = any(
            query in keyword.casefold()
            for keyword in item["keywords"]
        )

        if question_matches or keyword_matches:
            matches.append(item)

    return sorted(matches, key=lambda item: item["id"])


def create_ticket(title, description):
    """Create, save, and return a new ticket."""
    if TICKETS_PATH.exists():
        tickets = load_json(TICKETS_PATH)
    else:
        tickets = []

    new_id = max(
        (ticket["id"] for ticket in tickets),
        default=0
    ) + 1

    ticket = {
        "id": new_id,
        "title": title.strip(),
        "description": description.strip(),
        "status": "Open",
    }

    tickets.append(ticket)
    save_json(TICKETS_PATH, tickets)
    return ticket


def get_ticket(ticket_id):
    """Return a ticket dictionary, or None if it does not exist."""
    if not TICKETS_PATH.exists():
        return None

    tickets = load_json(TICKETS_PATH)

    for ticket in tickets:
        if ticket["id"] == ticket_id:
            return ticket

    return None


def ask_required_text(prompt):
    """Ask repeatedly until the user enters non-whitespace text."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty. Please try again.")


def handle_help(search_words):
    if not search_words:
        print("Usage: help <search text>")
        return

    search_text = " ".join(search_words)
    results = search_faq(search_text)

    if not results:
        print("No relevant answer found; use 'report' to submit an issue.")
        return

    for item in results:
        print(f"\nQ{item['id']}: {item['question']}")
        print(f"A: {item['answer']}")


def handle_report():
    title = ask_required_text("Enter the title of the issue: ")
    description = ask_required_text("Enter the description of the issue: ")

    ticket = create_ticket(title, description)
    print(f"Ticket #{ticket['id']} created successfully!")


def handle_status(ticket_id_text):
    try:
        ticket_id = int(ticket_id_text)
    except ValueError:
        print("Ticket ID must be a number.")
        return

    ticket = get_ticket(ticket_id)

    if ticket is None:
        print(f"Ticket #{ticket_id} was not found.")
        return

    print(f"Title: {ticket['title']}")
    print(f"Description: {ticket['description']}")
    print(f"Status: {ticket['status']}")


def main():
    try:
        validate_data_files()
    except FileNotFoundError as error:
        print(f"Startup error: {error}")
        return
    except (json.JSONDecodeError, ValueError) as error:
        print(f"Startup error: invalid JSON data. {error}")
        return
    except OSError as error:
        print(f"Startup error: could not read a data file. {error}")
        return

    print(MENU)

    while True:
        try:
            user_input = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            print(MENU)
            continue


        match user_input.split():
            case ["help", *search_words]:
                handle_help(search_words)

            case ["report"]:
                handle_report()

            case ["status", ticket_id]:
                handle_status(ticket_id)

            case ["status"]:
                print("Usage: status <ticket id>")

            case ["status", *_]:
                print("Usage: status <ticket id>")

            case ["commands"]:
                print(MENU)

            case ["exit"]:
                print("Goodbye!")
                break

            case _:
                print("Unknown command or invalid arguments.")
                print(MENU)


if __name__ == "__main__":
    main()
