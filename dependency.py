from typing import List

# External API that checks if a version supports a specific feature.
# You should NOT directly access the `minSupportedVersion`.
class VersionChecker:
    def __init__(self, minSupportedVersion: str):
        self.minSupportedVersion = minSupportedVersion
        self.callCount = 0

    def isSupported(self, version: str) -> bool:
        self.callCount += 1
        return self.compareVersions(version, self.minSupportedVersion) >= 0

    def getCallCount(self) -> int:
        return self.callCount

    def compareVersions(self, v1: str, v2: str) -> int:
        parts1 = v1.split(".")
        parts2 = v2.split(".")

        for i in range(3):
            num1 = int(parts1[i])
            num2 = int(parts2[i])
            if num1 != num2:
                return (num1 > num2) - (num1 < num2)
        return 0


class Solution:
    def __init__(self, checker: VersionChecker):
        self.checker = checker

    def findEarliestSupported(self, versions: List[str]) -> str:
        left, right = 0, len(versions) - 1
        while left < right:
            mid = (left + right) // 2
            if self.checker.isSupported(versions[mid]):
                right = mid
            else:
                left = mid + 1

        return versions[left]

    @staticmethod
    def main():
        Solution.test1()
        Solution.test2()
        Solution.test3()
        Solution.test4()
        Solution.test5()

    @staticmethod
    def test1():
        print("===== Test 1 =====")
        versions = ["101.1.2", "101.1.3", "101.2.1", "102.0.1", "103.3.2", "103.3.3"]
        checker = VersionChecker("103.3.2")
        solution = Solution(checker)
        result = solution.findEarliestSupported(versions)
        print(result)  # Expected: 103.3.2
        print("Total calls: " + str(checker.getCallCount()))

    @staticmethod
    def test2():
        print("\n===== Test 2 =====")
        versions = ["1.0.0", "1.0.1", "1.1.0", "2.0.0"]
        checker = VersionChecker("1.1.0")
        solution = Solution(checker)
        result = solution.findEarliestSupported(versions)
        print(result)  # Expected: 1.1.0
        print("Total calls: " + str(checker.getCallCount()))

    @staticmethod
    def test3():
        print("\n===== Test 3 =====")
        versions = ["3.1.5", "12.0.3", "15.8.22", "30.6.108", "45.2.7", "67.15.0", "89.3.45",
                   "100.20.5", "150.0.99", "200.10.15"]
        checker = VersionChecker("67.15.0")
        solution = Solution(checker)
        result = solution.findEarliestSupported(versions)
        print(result)  # Expected: 67.15.0
        print("Total calls: " + str(checker.getCallCount()))

    @staticmethod
    def test4():
        print("\n===== Test 4 =====")
        versions = ["0.0.1", "0.0.2", "0.1.0", "1.0.0"]
        checker = VersionChecker("0.0.1")
        solution = Solution(checker)
        result = solution.findEarliestSupported(versions)
        print(result)  # Expected: 0.0.1
        print("Total calls: " + str(checker.getCallCount()))

    @staticmethod
    def test5():
        print("\n===== Test 5 =====")
        versions = ["10.0.0", "20.0.0", "30.0.0", "40.0.0", "50.0.0"]
        checker = VersionChecker("50.0.0")
        solution = Solution(checker)
        result = solution.findEarliestSupported(versions)
        print(result)  # Expected: 50.0.0
        print("Total calls: " + str(checker.getCallCount()))


if __name__ == "__main__":
    Solution.main()