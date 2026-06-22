class MemoryAllocator:
    def __init__(self, total_capacity: int):
        if total_capacity <= 0:
            raise ValueError("capacity must be positive")

        # Free gaps are stored as half-open intervals: [start, end)
        self.free_blocks = [(0, total_capacity)]

        # allocated[address] = size
        self.allocated = {}

    def malloc(self, size: int) -> int:
        if size <= 0:
            raise ValueError("size must be positive")

        for i, (start, end) in enumerate(self.free_blocks):
            gap_size = end - start

            if gap_size >= size:
                ptr = start
                new_start = start + size

                # exact fit: remove the whole free block
                if new_start == end:
                    self.free_blocks.pop(i)
                else:
                    # shrink free block from the left
                    self.free_blocks[i] = (new_start, end)

                self.allocated[ptr] = size
                return ptr

        return -1  # no contiguous block large enough

    def free(self, ptr: int) -> bool:
        if ptr not in self.allocated:
            return False

        size = self.allocated.pop(ptr)
        new_start = ptr
        new_end = ptr + size

        # Find where this freed block belongs by address
        i = 0
        while i < len(self.free_blocks) and self.free_blocks[i][0] < new_start:
            i += 1

        merge_left = i > 0 and self.free_blocks[i - 1][1] == new_start
        merge_right = i < len(self.free_blocks) and new_end == self.free_blocks[i][0]

        if merge_left and merge_right:
            left_start, _ = self.free_blocks[i - 1]
            _, right_end = self.free_blocks[i]

            self.free_blocks[i - 1] = (left_start, right_end)
            self.free_blocks.pop(i)

        elif merge_left:
            left_start, _ = self.free_blocks[i - 1]
            self.free_blocks[i - 1] = (left_start, new_end)

        elif merge_right:
            _, right_end = self.free_blocks[i]
            self.free_blocks[i] = (new_start, right_end)

        else:
            self.free_blocks.insert(i, (new_start, new_end))

        return True
    


class MemoryAllocatorTreap:
    def __init__(self, total_capacity: int):
        if total_capacity <= 0:
            raise ValueError("capacity must be positive")

        # Free gaps are stored as half-open intervals: [start, end)
        self.free_blocks = [(0, total_capacity)]

        # allocated[address] = size
        self.allocated = {}

    def malloc(self, size: int) -> int:
        if size <= 0:
            raise ValueError("size must be positive")

        for i, (start, end) in enumerate(self.free_blocks):
            gap_size = end - start

            if gap_size >= size:
                ptr = start
                new_start = start + size

                # exact fit: remove the whole free block
                if new_start == end:
                    self.free_blocks.pop(i)
                else:
                    # shrink free block from the left
                    self.free_blocks[i] = (new_start, end)

                self.allocated[ptr] = size
                return ptr

        return -1  # no contiguous block large enough

    def free(self, ptr: int) -> bool:
        if ptr not in self.allocated:
            return False

        size = self.allocated.pop(ptr)
        new_start = ptr
        new_end = ptr + size

        # Find where this freed block belongs by address
        i = 0
        while i < len(self.free_blocks) and self.free_blocks[i][0] < new_start:
            i += 1

        merge_left = i > 0 and self.free_blocks[i - 1][1] == new_start
        merge_right = i < len(self.free_blocks) and new_end == self.free_blocks[i][0]

        if merge_left and merge_right:
            left_start, _ = self.free_blocks[i - 1]
            _, right_end = self.free_blocks[i]

            self.free_blocks[i - 1] = (left_start, right_end)
            self.free_blocks.pop(i)

        elif merge_left:
            left_start, _ = self.free_blocks[i - 1]
            self.free_blocks[i - 1] = (left_start, new_end)

        elif merge_right:
            _, right_end = self.free_blocks[i]
            self.free_blocks[i] = (new_start, right_end)

        else:
            self.free_blocks.insert(i, (new_start, new_end))

        return True