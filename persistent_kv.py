from abc import ABC, abstractmethod

INTEGER_SIZE = 8

# The Medium interface allows persisting and retrieving raw binary data.
class Medium(ABC):
    @abstractmethod
    def saveBlob(self, data):
        pass

    @abstractmethod
    def getBlob(self):
        pass

# An in-memory implementation of the Medium interface for testing purposes.
class InMemoryMedium(Medium):
    def __init__(self):
        self.storage = None

    def saveBlob(self, data):
        self.storage = data

    def getBlob(self):
        return self.storage

class KVStore:
    def __init__(self, medium):
        self.medium: Medium = medium
        self.store = {}
        self.is_shutdown = False

    def put(self, key, value):
        if self.is_shutdown:
            raise RuntimeError("Store is closed")
        self.store[key] = value

    def get(self, key):
        if self.is_shutdown:
            raise RuntimeError("Store is closed")
        return self.store.get(key, "")

    def shutdown(self):
        # serialize the data and save it to medium
        data = b""
        if self.store:
            data = self._serialize()

        self.medium.saveBlob(data)
        self.is_shutdown = True

    def restore(self):
        # load blob, deserialize it, and replace store
        data = self.medium.getBlob()
        if not data:
            self.store = {}
            return
        self.store = self._deserialize(data)

    def _serialize(self) -> bytes:
        # serialize the data and return blob
        data = []
        
        for key, value in self.store.items():
            key_bytes = key.encode("utf-8")
            key_len_bytes = self.serialize_int(len(key_bytes))

            value_bytes = value.encode("utf-8")
            value_len_bytes = self.serialize_int(len(value_bytes))

            data.extend([
                key_len_bytes, key_bytes, value_len_bytes, value_bytes
            ])

        return b"".join(data)


    def _deserialize(self, data: bytes) -> dict:
        # deserialize data and populate dict
        # 4key16value1
        store = {}
        pos = 0
        
        while pos < len(data):
            key, pos = self.read_item(data, pos)

            value, pos = self.read_item(data, pos)

            store[key] = value
            
        return store


    def serialize_int(self, num: int) -> bytes:
        return num.to_bytes(INTEGER_SIZE, "big")

    def deserialize_int(self, num: bytes) -> int:
        return int.from_bytes(num, "big")

    def read_item(self, data: bytes, pos: int):
        if (pos + INTEGER_SIZE) > len(data):
            raise ValueError("Corrupt")

        key_len_bytes = data[pos:pos+INTEGER_SIZE]
        key_len = self.deserialize_int(key_len_bytes)
        pos += INTEGER_SIZE

        if (pos + key_len) > len(data):
            raise ValueError("Corrupt")

        key_bytes = data[pos:pos+key_len]
        key = key_bytes.decode("utf-8")
        pos += key_len

        return key, pos

    @staticmethod
    def main(args):
        KVStore.test1()
        KVStore.test2()
        KVStore.test3()

    @staticmethod
    def test1():
        print("===== Test 1 =====")

        medium = InMemoryMedium()
        store1 = KVStore(medium)
        store1.put("key1", "value1")
        store1.put("key2", "value2_is_longer")
        store1.put("key3", "value3")
        assert store1.get("key1") == "value1"  # Expected: "value1"
        assert store1.get("key4") == ""  # Expected: ""
        store1.shutdown()

        store2 = KVStore(medium)
        assert store2.get("key1") == ""  # Expected: ""
        store2.put("key4", "value4")

        store2.restore()
        assert store2.get("key1") == "value1"  # Expected: "value1"
        assert store2.get("key2") == "value2_is_longer"
        assert store2.get("key3") == "value3"
        assert store2.get("key4") == ""  # Expected: ""


    @staticmethod
    def test2():
        print("\n===== Test 2 =====")

        medium = InMemoryMedium()
        store1 = KVStore(medium)
        store1.put("counter", "1")
        store1.put("status", "active")
        print(store1.get("counter"))  # Expected: "1"
        print(store1.get("status"))  # Expected: "active"
        store1.shutdown()

        store2 = KVStore(medium)
        store2.restore()
        store2.put("counter", "2")
        store2.put("status", "inactive")
        store2.put("new_field", "added")
        print(store2.get("counter"))  # Expected: "2"
        print(store2.get("status"))  # Expected: "inactive"
        print(store2.get("new_field"))  # Expected: "added"
        store2.shutdown()

        store3 = KVStore(medium)
        store3.restore()
        print(store3.get("counter"))  # Expected: "2"
        print(store3.get("status"))  # Expected: "inactive"
        print(store3.get("new_field"))  # Expected: "added"

    @staticmethod
    def test3():
        print("\n===== Test 3 =====")

        medium = InMemoryMedium()
        store1 = KVStore(medium)
        store1.put("emoji_key_😊", "emoji_value_🎉")
        store1.put("unicode_key_中文", "unicode_value_日本語")
        store1.put("empty_value", "")
        print(store1.get("emoji_key_😊"))  # Expected: "emoji_value_🎉"
        print(store1.get("empty_value"))  # Expected: ""
        store1.shutdown()

        store2 = KVStore(medium)
        store2.restore()
        print(store2.get("emoji_key_😊"))  # Expected: "emoji_value_🎉"
        print(store2.get("unicode_key_中文"))  # Expected: "unicode_value_日本語"
        print(store2.get("empty_value"))  # Expected: ""
        print(store2.get("nonexistent_key"))  # Expected: ""

if __name__ == "__main__":
    KVStore.main([])