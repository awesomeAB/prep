from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Tuple

INTEGER_SIZE = 8 

# The Medium interface allows persisting and retrieving raw binary data.
class Medium(ABC):
    @abstractmethod
    def saveBlob(self, data: bytes) -> None:
        pass

    @abstractmethod
    def getBlob(self) -> Optional[bytes]:
        pass

# An in-memory implementation of the Medium interface for testing purposes.
# Supports splitting data into multiple parts based on a size limit.
class InMemoryMedium(Medium):
    def __init__(self, sizeLimit: int):
        self.sizeLimit = sizeLimit
        self.parts: List[bytes] = []

    def saveBlob(self, data: bytes) -> None:
        pos = 0
        self.parts = []

        while pos < len(data):
            chunk = data[pos:pos+self.sizeLimit]
            self.parts.append(chunk)
            pos += self.sizeLimit

    def getBlob(self) -> Optional[bytes]:
        return b"".join(self.parts)


class KVStore:
    def __init__(self, medium: Medium):
        self.medium = medium
        self.store = {}

    def put(self, key: str, value: str) -> None:
        self.store[key] = value

    def get(self, key: str) -> str:
        return self.store.get(key, "")

    def shutdown(self) -> None:
        data = b""

        if self.store:
            data = self._serialize()
        
        self.medium.saveBlob(data)

    def restore(self) -> None:
        data = self.medium.getBlob()
        if not data:
            self.store = {}
            return
            
        self.store = self._deserialize(data)

    def _serialize(self) -> bytes:
        data = []

        for key,value in self.store.items():
            key_bytes = key.encode("utf-8")
            key_len = self.serialize_int(len(key_bytes))

            value_bytes = value.encode("utf-8")
            value_len = self.serialize_int(len(value_bytes))

            data.extend(
                [key_len,key_bytes,value_len,value_bytes]
            )
        
        return b"".join(data)

    
    def _deserialize(self, data: bytes) -> Dict[str, str]:
        store = {}
        pos = 0

        while pos < len(data):
            key, pos = self.read_item(data, pos)
            value, pos = self.read_item(data, pos)

            store[key] = value

        return store

    def read_item(self, data: bytes, pos: int) -> Tuple[str, int]:
        item_len = self.deserialize_int(data[pos:pos+INTEGER_SIZE])
        pos+= INTEGER_SIZE

        item_bytes = data[pos:pos+item_len]
        item = item_bytes.decode("utf-8")
        pos+=item_len

        return item,pos

    def serialize_int(self, num: int) -> bytes:
        return num.to_bytes(INTEGER_SIZE, "big")
    
    def deserialize_int(self, data: bytes) -> int:
        return int.from_bytes(data, "big")

    @staticmethod
    def main(args: List[str]) -> None:
        KVStore.test1()
        KVStore.test2()

    @staticmethod
    def test1() -> None:
        print("===== Test 1 =====")

        medium = InMemoryMedium(64)
        store1 = KVStore(medium)
        store1.put("user1", "Alice_Johnson_from_New_York")
        store1.put("user2", "Bob_Smith_from_Los_Angeles")
        store1.put("user3", "Charlie_Brown_from_Chicago")
        store1.put("user4", "Diana_Prince_from_San_Francisco")
        store1.put("user5", "Eve_Williams_from_Seattle")
        print(store1.get("user1"))  # Expected: "Alice_Johnson_from_New_York"
        print(store1.get("user3"))  # Expected: "Charlie_Brown_from_Chicago"
        print(store1.get("user_nonexistent"))  # Expected: ""
        store1.shutdown()

        store2 = KVStore(medium)
        print(store2.get("user1"))  # Expected: ""
        store2.put("temp_key", "temp_value")
        store2.restore()
        print(store2.get("user1"))  # Expected: "Alice_Johnson_from_New_York"
        print(store2.get("user2"))  # Expected: "Bob_Smith_from_Los_Angeles"
        print(store2.get("user5"))  # Expected: "Eve_Williams_from_Seattle"
        print(store2.get("temp_key"))  # Expected: ""

    @staticmethod
    def test2() -> None:
        print("\n===== Test 2 (Large Value) =====")

        medium = InMemoryMedium(32)
        store1 = KVStore(medium)

        # Create a large value that exceeds the size limit (500 characters)
        largeValue = []
        largeValue.append("ABCDEFGHIJ" * 50)
        largeData = "".join(largeValue)

        store1.put("large_key", largeData)
        store1.put("small_key", "small_value")
        print("Length: " + str(len(store1.get("large_key"))))  # Expected: 500
        print(store1.get("small_key"))  # Expected: "small_value"
        store1.shutdown()

        store2 = KVStore(medium)
        store2.restore()
        print("Length: " + str(len(store2.get("large_key"))))  # Expected: 500
        print(store2.get("small_key"))  # Expected: "small_value"
        store2.put("large_key", "updated_value")
        store2.put("new_key", "new_data")
        store2.shutdown()

        store3 = KVStore(medium)
        store3.restore()
        print(store3.get("large_key"))  # Expected: "updated_value"
        print(store3.get("new_key"))  # Expected: "new_data"

if __name__ == "__main__":
    KVStore.main([])