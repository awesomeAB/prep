from typing import Dict, List, Callable, TypeVar, Type, Any
from collections import defaultdict

class ChatApp:
    def __init__(self):
        self.channels: Dict[str, 'Channel'] = {}

    def createChannel(self, channelName: str):
        if channelName not in self.channels:
            channel = Channel()
            self.channels[channelName] = channel
            self.registerAllBots(channel)

    def sendMessage(self, channelName: str, name: str, text: str):
        channel = self.channels.get(channelName)
        if channel is None:
            return

        channel.messages.append(f"{name}: {text}")
        channel.eventBus.publish(UserMessageEvent(name, text))

    def getMessages(self, channelName: str) -> List[str]:
        channel = self.channels.get(channelName)
        if channel is None:
            return []

        return list(channel.messages)

    def registerAllBots(self, channel: 'Channel'):
        AwayBot().init(channel)
        MeetBot().init(channel)
        TacoBot().init(channel)


class Channel:
    def __init__(self):
        self.messages: List[str] = []
        self.awayMap: Dict[str, str] = {}
        self.tacoMap: Dict[str, int] = {}
        self.eventBus = EventBus()

    def push(self, line: str):
        self.messages.append(line)


# ==================== Event ====================
T = TypeVar('T')

class EventBus:
    def __init__(self):
        self.handlers: Dict[Type, List[Callable]] = defaultdict(list)

    def subscribe(self, eventType: Type[T], handler: Callable[[T], None]):
        self.handlers[eventType].append(handler)

    def publish(self, event: T):
        eventType = type(event)
        if eventType in self.handlers:
            eventHandlers = self.handlers[eventType]
            for handler in eventHandlers:
                handler(event)


class UserMessageEvent:
    def __init__(self, name: str, text: str):
        self.name = name
        self.text = text


class AwaySetEvent:
    def __init__(self, name: str, reason: str):
        self.name = name
        self.reason = reason


class AwayNotifyEvent:
    def __init__(self, name: str, reason: str):
        self.name = name
        self.reason = reason


# ==================== Bot ====================
class Bot:
    def init(self, channel: Channel):
        pass


class AwayBot(Bot):
    def __init__(self):
        self.channel: Channel = None

    def init(self, channel: Channel):
        self.channel = channel

        channel.eventBus.subscribe(UserMessageEvent, self.handleUserMessage)
        channel.eventBus.subscribe(AwayNotifyEvent, self.handleAwayNotify)
        channel.eventBus.subscribe(AwaySetEvent, self.handleAwaySet)

    def handleUserMessage(self, event: UserMessageEvent):
        text = event.text
        if text.startswith("/away "):
            reason = text[6:]
            name = event.name

            self.channel.push(f"AwayBot: {name} is away: {reason}")
            self.channel.eventBus.publish(AwaySetEvent(name, reason))

    def handleAwayNotify(self, event: AwayNotifyEvent):
        self.channel.push(f"AwayBot: {event.name} is away: {event.reason}")

    def handleAwaySet(self, event: AwaySetEvent):
        self.channel.awayMap[event.name] = event.reason


class MeetBot(Bot):
    def __init__(self):
        self.channel: Channel = None

    def init(self, channel: Channel):
        self.channel = channel

        channel.eventBus.subscribe(UserMessageEvent, self.handleUserMessage)

    def handleUserMessage(self, event: UserMessageEvent):
        text = event.text
        if text.startswith("/meet "):
            target = text[6:]
            sender = event.name

            awayMap = self.channel.awayMap

            # Check if either participant is away and notify
            if target in awayMap:
                self.channel.eventBus.publish(AwayNotifyEvent(target, awayMap[target]))

            # Announce the meeting
            self.channel.push(
                f"MeetBot: Google Meet with @{sender}, and {target} starting at /abc-def-123")

            # Mark both as away
            self.channel.eventBus.publish(AwaySetEvent(sender, f"@{sender} may be in a meeting right now"))
            self.channel.eventBus.publish(AwaySetEvent(target, f"@{target} may be in a meeting right now"))


class TacoBot(Bot):
    def __init__(self):
        self.channel: Channel = None

    def init(self, channel: Channel):
        self.channel = channel

        channel.eventBus.subscribe(UserMessageEvent, self.handleUserMessage)

    def handleUserMessage(self, event: UserMessageEvent):
        text = event.text
        if text.startswith("/givetaco "):
            parts = text.split(" ")
            if len(parts) >= 2:
                recipient = parts[1]
                giver = event.name

                tacoCount = 1
                if len(parts) >= 3:
                    tacoCount = int(parts[2])

                tacoMap = self.channel.tacoMap
                currentTacos = 0
                if recipient in tacoMap:
                    currentTacos = tacoMap[recipient]

                newTacos = currentTacos + tacoCount
                tacoMap[recipient] = newTacos

                tacoWord = "taco" if tacoCount == 1 else "tacos"
                totalTacoWord = "taco" if newTacos == 1 else "tacos"
                self.channel.push(f"TacoBot: @{giver} gave {recipient} {tacoCount} {tacoWord}. {recipient} now has {newTacos} {totalTacoWord}.")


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