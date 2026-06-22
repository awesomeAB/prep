from typing import List, Dict, Callable, Any, Type
from collections import defaultdict

from collections import defaultdict
from typing import List


class Bot:
    def handle(self, sender: str, text: str, app: "ChatApp") -> None:
        pass


class AwayBot(Bot):
    def handle(self, sender: str, text: str, app: "ChatApp") -> None:
        if not text.startswith("/away "):
            return

        reason = text[len("/away "):]
        app.away[sender] = reason
        app.messages.append(f"AwayBot: {sender} is away: {reason}")


class TacoBot(Bot):
    def handle(self, sender: str, text: str, app: "ChatApp") -> None:
        if not text.startswith("/givetaco "):
            return

        parts = text.split()

        recipient = parts[1]          # e.g. "@justin"
        count = 1

        if len(parts) == 3:
            count = int(parts[2])

        app.tacos[recipient] += count
        total = app.tacos[recipient]

        taco_word = "taco" if count == 1 else "tacos"
        total_word = "taco" if total == 1 else "tacos"

        app.messages.append(
            f"TacoBot: @{sender} gave {recipient} {count} {taco_word}. "
            f"{recipient} now has {total} {total_word}."
        )


class MeetBot(Bot):
    def handle(self, sender: str, text: str, app: "ChatApp") -> None:
        if not text.startswith("/meet "):
            return

        parts = text.split()
        target = parts[1]             # e.g. "David" or "Alice"

        # If target is away, AwayBot-style message comes first.
        if target in app.away:
            reason = app.away[target]
            app.messages.append(f"AwayBot: {target} is away: {reason}")

        app.messages.append(
            f"MeetBot: Google Meet with @{sender}, and {target} starting at /abc-def-123"
        )

        app.away[sender] = f"@{sender} may be in a meeting right now"
        app.away[target] = f"@{target} may be in a meeting right now"


class ChatApp:
    def __init__(self):
        self.messages = []
        self.away = {}                 # user -> reason
        self.tacos = defaultdict(int)  # recipient -> count

        self.bots = [
            AwayBot(),
            TacoBot(),
            MeetBot()
        ]

    def sendMessage(self, name: str, text: str) -> None:
        self.messages.append(f"{name}: {text}")

        for bot in self.bots:
            bot.handle(name, text, self)

    def getMessages(self) -> List[str]:
        return list(self.messages)

def test1():
    print("===== Test 1 =====")
    app = ChatApp()

    app.sendMessage("Alice", "Hello")
    app.sendMessage("Bob", "Hi")
    app.sendMessage("Alice", "Nice job on your presentations")
    app.sendMessage("Cindy", "/givetaco @justin")
    app.sendMessage("Bob", "/givetaco @justin 2")
    app.sendMessage("Alice", "Bob let's meet")
    app.sendMessage("Bob", "/meet Alice")
    app.sendMessage("David", "/away out for lunch")
    app.sendMessage("Emily", "Anyone around?")
    app.sendMessage("Frank", "/meet David")

    print(app.getMessages())
    # Expected: ["Alice: Hello",
    # "Bob: Hi",
    # "Alice: Nice job on your presentations",
    # "Cindy: /givetaco @justin",
    # "TacoBot: @Cindy gave @justin 1 taco. @justin now has 1 taco.",
    # "Bob: /givetaco @justin 2",
    # "TacoBot: @Bob gave @justin 2 tacos. @justin now has 3 tacos.",
    # "Alice: Bob let's meet",
    # "Bob: /meet Alice",
    # "MeetBot: Google Meet with @Bob, and Alice starting at /abc-def-123",
    # "David: /away out for lunch",
    # "AwayBot: David is away: out for lunch",
    # "Emily: Anyone around?",
    # "Frank: /meet David",
    # "AwayBot: David is away: out for lunch",
    # "MeetBot: Google Meet with @Frank, and David starting at /abc-def-123"]

def test2():
    print("\n===== Test 2 =====")
    app = ChatApp()

    app.sendMessage("Alice", "/away on vacation")
    app.sendMessage("Bob", "/away sick today")
    app.sendMessage("Charlie", "/meet Alice")
    app.sendMessage("David", "Hello everyone")
    app.sendMessage("Eve", "/meet Bob")

    print(app.getMessages())
    # Expected: ["Alice: /away on vacation",
    # "AwayBot: Alice is away: on vacation",
    # "Bob: /away sick today",
    # "AwayBot: Bob is away: sick today",
    # "Charlie: /meet Alice",
    # "AwayBot: Alice is away: on vacation",
    # "MeetBot: Google Meet with @Charlie, and Alice starting at /abc-def-123",
    # "David: Hello everyone",
    # "Eve: /meet Bob",
    # "AwayBot: Bob is away: sick today",
    # "MeetBot: Google Meet with @Eve, and Bob starting at /abc-def-123"]

if __name__ == "__main__":
    test1()
    test2()