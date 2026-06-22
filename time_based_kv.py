from collections import defaultdict

class TimeMap:
    def __init__(self):
        self.timeMap = defaultdict(list)

    def set(self, key, value, timestamp):
        """Store value for key at timestamp."""
        self.timeMap[key].append((timestamp, value))

    def get(self, key, timestamp):
        """Return latest value for key at or before timestamp, or None."""
        
        values = self.timeMap.get(key, [])
        
        ans = None
        
        left, right = 0, len(values) - 1
        
        while left <= right:
            mid = (left + right) // 2
            
            if values[mid][0] <= timestamp:
                ans = values[mid][1]
                left = mid + 1
            else:
                right = mid - 1

        
        return ans
        
Solution = TimeMap
