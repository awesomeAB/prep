from collections import defaultdict
from typing import List, Dict


class Channel:
    def __init__(self, bots):
        self.messages: List[str] = []
        self.away: Dict[str, str] = {}
        self.tacos = defaultdict(int)
        self.bots = bots

    def push(self, msg: str) -> None:
        self.messages.append(msg)

    def mark_away(self, user: str, reason: str) -> None:
        self.away[user] = reason

    def is_away(self, user: str) -> bool:
        return user in self.away

    def away_message(self, user: str) -> str:
        return f"AwayBot: {user} is away: {self.away[user]}"


class Bot:
    def handle(self, sender: str, text: str, channel: Channel) -> None:
        pass


class AwayBot(Bot):
    def handle(self, sender: str, text: str, channel: Channel) -> None:
        if not text.startswith("/away "):
            return

        reason = text[len("/away "):]
        channel.mark_away(sender, reason)
        channel.push(f"AwayBot: {sender} is away: {reason}")


class TacoBot(Bot):
    def handle(self, sender: str, text: str, channel: Channel) -> None:
        if not text.startswith("/givetaco "):
            return

        parts = text.split()
        recipient = parts[1]
        count = int(parts[2]) if len(parts) == 3 else 1

        channel.tacos[recipient] += count
        total = channel.tacos[recipient]

        taco_word = "taco" if count == 1 else "tacos"
        total_word = "taco" if total == 1 else "tacos"

        channel.push(
            f"TacoBot: @{sender} gave {recipient} {count} {taco_word}. "
            f"{recipient} now has {total} {total_word}."
        )


class MeetBot(Bot):
    def handle(self, sender: str, text: str, channel: Channel) -> None:
        if not text.startswith("/meet "):
            return

        target = text[len("/meet "):]

        if channel.is_away(target):
            channel.push(channel.away_message(target))

        channel.push(
            f"MeetBot: Google Meet with @{sender}, and {target} starting at /abc-def-123"
        )

        channel.mark_away(sender, f"@{sender} may be in a meeting right now")
        channel.mark_away(target, f"@{target} may be in a meeting right now")


class ChatApp:
    def __init__(self):
        self.channels = {}
        self.bot_classes = [AwayBot, TacoBot, MeetBot]

    def createChannel(self, channelName: str) -> None:
        if channelName in self.channels:
            return

        bots = [BotClass() for BotClass in self.bot_classes]
        self.channels[channelName] = Channel(bots)

    def sendMessage(self, channelName: str, name: str, text: str) -> None:
        if channelName not in self.channels:
            return

        channel = self.channels[channelName]
        channel.push(f"{name}: {text}")

        if text.startswith("/"):
            for bot in channel.bots:
                bot.handle(name, text, channel)

    def getMessages(self, channelName: str) -> List[str]:
        if channelName not in self.channels:
            return []

        return list(self.channels[channelName].messages)


def test1():
    print("===== Test 1 =====")
    app = ChatApp()
    app.createChannel("general")
    app.createChannel("dev")

    app.sendMessage("general", "Alice", "Hello")
    app.sendMessage("general", "Bob", "Hi")
    app.sendMessage("general", "Alice", "Nice job on your presentations")
    app.sendMessage("general", "Cindy", "/givetaco @justin")
    app.sendMessage("general", "Bob", "/givetaco @justin 2")
    app.sendMessage("general", "Alice", "Bob let's meet")
    app.sendMessage("general", "Bob", "/meet Alice")
    app.sendMessage("general", "David", "/away out for lunch")
    app.sendMessage("general", "Emily", "Anyone around?")
    app.sendMessage("general", "Frank", "/meet David")
    app.sendMessage("dev", "Alice", "/givetaco @justin 2")

    print(app.getMessages("general"))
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

    print(app.getMessages("dev"))
    # Expected: ["Alice: /givetaco @justin 2",
    # "TacoBot: @Alice gave @justin 2 tacos. @justin now has 2 tacos."]


def test2():
    print("\n===== Test 2 =====")
    app = ChatApp()
    app.createChannel("general")

    app.sendMessage("general", "Alice", "/away on vacation")
    app.sendMessage("general", "Bob", "/away sick today")
    app.sendMessage("general", "Charlie", "/meet Alice")
    app.sendMessage("general", "David", "Hello everyone")
    app.sendMessage("general", "Eve", "/meet Bob")

    print(app.getMessages("general"))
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


def test3():
    print("\n===== Test 3 =====")
    app = ChatApp()
    app.createChannel("channel1")
    app.createChannel("channel2")
    app.createChannel("channel3")

    app.sendMessage("channel1", "Alice", "/givetaco @Bob 3")
    app.sendMessage("channel1", "Charlie", "/away lunch break")
    app.sendMessage("channel2", "Alice", "/givetaco @Bob 5")
    app.sendMessage("channel3", "Dana", "/meet Alice")

    print(app.getMessages("channel1"))
    # Expected: ["Alice: /givetaco @Bob 3",
    # "TacoBot: @Alice gave @Bob 3 tacos. @Bob now has 3 tacos.",
    # "Charlie: /away lunch break",
    # "AwayBot: Charlie is away: lunch break"]

    print(app.getMessages("channel2"))
    # Expected: ["Alice: /givetaco @Bob 5",
    # "TacoBot: @Alice gave @Bob 5 tacos. @Bob now has 5 tacos."]

    print(app.getMessages("channel3"))
    # Expected: ["Dana: /meet Alice",
    # "MeetBot: Google Meet with @Dana, and Alice starting at /abc-def-123"]


if __name__ == "__main__":
    test1()
    test2()
    test3()