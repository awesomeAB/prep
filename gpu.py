from typing import List
from dataclasses import dataclass

@dataclass
class CreditGrant:
    id: str
    amount: int
    startTime: int
    expirationTime: int

class CreditSystem:
    def __init__(self, ):
        self.grants: List[CreditGrant] = []
        self.subtracts = {}

    def grantCredit(self, id: str, amount: int, startTime: int, expirationTime: int) -> None:
        self.grants.append(
            CreditGrant(id, amount, startTime, expirationTime)
        )

    def subtract(self, amount: int, timestamp: int) -> None:
        self.subtracts[timestamp] = amount

    def getBalance(self, timestamp: int) -> int:
        balance = 0
        for grant in sorted(self.grants, key=lambda g: g.expirationTime):
            if grant.startTime <= timestamp < grant.expirationTime:
                balance+=grant.amount
        
        balance -= self.subtracts.get(timestamp, 0)
        return balance if balance >= 0 else -1
    

from enum import IntEnum
import heapq

class EventType(IntEnum):
    ADD = 0
    EXPIRE = 1
    SUBTRACT = 2

@dataclass
class CreditEvent:
    timestamp: int
    type: EventType
    credit_id: str = ""
    expiration: int = 0
    amount: int = 0


class CreditSystemEventBased:
    def __init__(self, ):
        self.events: List[CreditEvent] = []

    def grantCredit(self, id: str, amount: int, startTime: int, expirationTime: int) -> None:
        self.events.append(
            CreditEvent(
                credit_id=id,
                amount=amount,
                timestamp=startTime,
                expiration=expirationTime,
                type=EventType.ADD
            )
        )
        self.events.append(
            CreditEvent(
                credit_id=id,
                timestamp=expirationTime,
                type=EventType.EXPIRE
            )
        )

    def subtract(self, amount: int, timestamp: int) -> None:
        self.events.append(
            CreditEvent(
                timestamp=timestamp,
                amount=amount,
                type=EventType.SUBTRACT
            )
        )

    def getBalance(self, timestamp: int) -> int:
        balance = 0
        active_grants = [] # heap for earliest expiring grants
        remaining = {} # grant_id -> remaining amount

        for event in sorted(self.events, key=lambda e: (e.timestamp, e.type.value)):
            if event.timestamp > timestamp:
                break

            if event.type is EventType.ADD:
                balance += event.amount
                remaining[event.credit_id] = event.amount
                heapq.heappush(active_grants, (event.expiration, event.credit_id))

            elif event.type is EventType.EXPIRE:
                balance-=remaining[event.credit_id]
                remaining[event.credit_id] = 0
                # lazily remove active grant
            
            elif event.type is EventType.SUBTRACT:
                amount_to_spend = event.amount

                while amount_to_spend > 0 and active_grants:
                    expiration,credit_id = heapq.heappop(active_grants)

                    if event.timestamp >= expiration:
                        continue

                    remaining_amount = remaining[credit_id]
                    amount_spent = min(amount_to_spend, remaining_amount)

                    amount_to_spend -= amount_spent
                    remaining_amount -= amount_spent
                    balance -= amount_spent

                    remaining[credit_id] = remaining_amount

                    if remaining_amount > 0:
                        heapq.heappush(active_grants, (expiration, credit_id))
                
                if amount_to_spend > 0:
                    return -1
        
        return balance
                        


if __name__ == "__main__":
    import unittest


    class TestCreditSystem(unittest.TestCase):
        def test_empty_balance_is_zero(self):
            credits = CreditSystem()

            self.assertEqual(credits.getBalance(10), 0)

        def test_grant_is_active_between_start_and_expiration(self):
            credits = CreditSystem()
            credits.grantCredit("grant-1", amount=100, startTime=10, expirationTime=20)

            self.assertEqual(credits.getBalance(9), 0)
            self.assertEqual(credits.getBalance(10), 100)
            self.assertEqual(credits.getBalance(19), 100)
            self.assertEqual(credits.getBalance(20), 0)

        def test_overlapping_grants_are_summed(self):
            credits = CreditSystem()
            credits.grantCredit("grant-1", amount=100, startTime=1, expirationTime=10)
            credits.grantCredit("grant-2", amount=50, startTime=5, expirationTime=8)

            self.assertEqual(credits.getBalance(4), 100)
            self.assertEqual(credits.getBalance(5), 150)
            self.assertEqual(credits.getBalance(8), 100)

        def test_subtract_at_timestamp_reduces_balance(self):
            credits = CreditSystem()
            credits.grantCredit("grant-1", amount=100, startTime=1, expirationTime=10)
            credits.subtract(amount=30, timestamp=5)

            self.assertEqual(credits.getBalance(5), 70)

        def test_subtract_more_than_available_returns_negative_one(self):
            credits = CreditSystem()
            credits.grantCredit("grant-1", amount=100, startTime=1, expirationTime=10)
            credits.subtract(amount=150, timestamp=5)

            self.assertEqual(credits.getBalance(5), -1)


    class TestCreditSystemEventBased(unittest.TestCase):
        def test_empty_balance_is_zero(self):
            credits = CreditSystemEventBased()

            self.assertEqual(credits.getBalance(10), 0)

        def test_grant_is_active_between_start_and_expiration(self):
            credits = CreditSystemEventBased()
            credits.grantCredit("grant-1", amount=100, startTime=10, expirationTime=20)

            self.assertEqual(credits.getBalance(9), 0)
            self.assertEqual(credits.getBalance(10), 100)
            self.assertEqual(credits.getBalance(19), 100)
            self.assertEqual(credits.getBalance(20), 0)

        def test_subtract_is_cumulative_for_future_balances(self):
            credits = CreditSystemEventBased()
            credits.grantCredit("grant-1", amount=100, startTime=1, expirationTime=10)
            credits.subtract(amount=30, timestamp=5)

            self.assertEqual(credits.getBalance(5), 70)
            self.assertEqual(credits.getBalance(6), 70)

        def test_subtract_uses_earliest_expiring_grant_first(self):
            credits = CreditSystemEventBased()
            credits.grantCredit("short", amount=50, startTime=1, expirationTime=5)
            credits.grantCredit("long", amount=100, startTime=1, expirationTime=10)
            credits.subtract(amount=60, timestamp=2)

            self.assertEqual(credits.getBalance(3), 90)
            self.assertEqual(credits.getBalance(5), 90)

        def test_subtract_more_than_available_returns_negative_one(self):
            credits = CreditSystemEventBased()
            credits.grantCredit("grant-1", amount=100, startTime=1, expirationTime=10)
            credits.subtract(amount=150, timestamp=5)

            self.assertEqual(credits.getBalance(5), -1)


    unittest.main()
