from typing import List, Set

# External API that checks if a version supports a specific feature.
# You should NOT directly access the supported versions set.
class VersionChecker:
    def __init__(self, supportedVersions: Set[str]):
        self.supportedVersions = supportedVersions
        self.callCount = 0

    def isSupported(self, version: str) -> bool:
        self.callCount += 1
        return version in self.supportedVersions

    def getCallCount(self) -> int:
        return self.callCount

class Solution:
    def __init__(self, checker: VersionChecker):
        self.checker = checker
        self.cache = {}

    def is_supported(self, version: str) -> bool:
        if version not in self.cache:
            self.cache[version] = self.checker.isSupported(version)
        return self.cache[version]
    

    def get_groups(self, versions: List[str], level: int):
        groups = []

        for version in versions:
            parts = version.split(".") # ["1", "0", "1"]
            key = ".".join(parts[:level])

            if not groups or groups[-1][0] != key:
                groups.append((key, [version]))
            else:
                groups[-1][1].append(version)
            
        return groups


    def find_first_supported_group(self, groups):
        left, right = 0, len(groups) - 1

        while left < right:
            mid = (left + right) // 2
            group_versions = groups[mid][1]

            if self.is_supported(group_versions[-1]):
                right = mid
            else:
                left = mid + 1
        
        return groups[left][1]

    def findEarliestSupported(self, versions: List[str]) -> str:
        # 1. Find earliest supported MAJOR group
        major_groups = self.get_groups(versions, 1)
        target_major_versions = self.find_first_supported_group(major_groups)

        # 2. Find earliest supported MINOR group inside that MAJOR
        minor_groups = self.get_groups(target_major_versions, 2)
        target_minor_versions = self.find_first_supported_group(minor_groups)

        # 3. Binary search versions inside that MAJOR.MINOR group
        left, right = 0, len(target_minor_versions) - 1

        while left < right:
            mid = (left + right) // 2

            if self.is_supported(target_minor_versions[mid]):
                right = mid
            else:
                left = mid + 1

        return target_minor_versions[left]


def test1():
    print("===== Test 1 =====")
    supported = {"1.0.1", "1.0.2", "1.0.3", "1.1.0", "2.0.0"}
    versions = ["1.0.0", "1.0.1", "1.0.2", "1.0.3", "1.1.0", "2.0.0"]
    
    checker = VersionChecker(supported)
    solution = Solution(checker)
    result = solution.findEarliestSupported(versions)
    print(result)  # Expected: 1.0.1
    print("Total calls: " + str(checker.getCallCount()))

def test2():
    print("\n===== Test 2 =====")
    supported = {"1.10.17", "1.10.18", "1.10.19", "1.11.1", "2.5.1"}
    versions = ["1.10.17", "1.10.18", "1.10.19", "1.11.0", "1.11.1", "2.0.0", "2.4.1",
                "2.4.2", "2.5.1"]
    
    checker = VersionChecker(supported)
    solution = Solution(checker)
    result = solution.findEarliestSupported(versions)
    print(result)  # Expected: 1.10.17
    print("Total calls: " + str(checker.getCallCount()))

def test3():
    print("\n===== Test 3 =====")
    supported = {"5.3.0", "5.3.5", "10.1.9", "15.7.8", "20.5.12"}
    versions = ["5.2.1", "5.2.3", "5.3.0", "5.3.5", "10.0.8", "10.1.2", "10.1.9",
                "15.7.3", "15.7.8", "20.5.12"]
    
    checker = VersionChecker(supported)
    solution = Solution(checker)
    result = solution.findEarliestSupported(versions)
    print(result)  # Expected: 5.3.0
    print("Total calls: " + str(checker.getCallCount()))

def test4():
    print("\n===== Test 4 =====")
    supported = {"7.2.0", "11.1.2", "11.3.1"}
    versions = ["3.1.5", "3.1.9", "3.2.0", "7.0.1", "7.0.3", "7.2.0", "11.0.0", "11.0.4",
                "11.1.0", "11.1.2", "11.3.1"]
    
    checker = VersionChecker(supported)
    solution = Solution(checker)
    result = solution.findEarliestSupported(versions)
    print(result)  # Expected: 7.2.0
    print("Total calls: " + str(checker.getCallCount()))

def test5():
    print("\n===== Test 5 =====")
    supported = {"30.1.5"}
    versions = ["10.0.0", "10.1.0", "20.0.0", "30.0.0", "30.1.0", "30.1.5"]
    
    checker = VersionChecker(supported)
    solution = Solution(checker)
    result = solution.findEarliestSupported(versions)
    print(result)  # Expected: 30.1.5
    print("Total calls: " + str(checker.getCallCount()))

def test6():
    print("\n===== Test 6 =====")
    supported = {"1.1.5", "1.1.6", "1.2.1", "2.0.0"}
    versions = ["1.0.0", "1.0.2", "1.1.0", "1.1.5", "1.1.6", "1.2.0", "1.2.1", "2.0.0"]
    
    checker = VersionChecker(supported)
    solution = Solution(checker)
    result = solution.findEarliestSupported(versions)
    print(result)  # Expected: 1.1.5
    print("Total calls: " + str(checker.getCallCount()))

def test7():
    print("\n===== Test 7 =====")
    supported = {"0.0.0", "0.0.1", "0.1.0", "1.0.0"}
    versions = ["0.0.0", "0.0.1", "0.1.0", "1.0.0"]
    
    checker = VersionChecker(supported)
    solution = Solution(checker)
    result = solution.findEarliestSupported(versions)
    print(result)  # Expected: 0.0.0
    print("Total calls: " + str(checker.getCallCount()))

def test8():
    print("\n===== Test 8 =====")
    supported = {"7.7.7"}
    versions = ["7.7.7"]
    
    checker = VersionChecker(supported)
    solution = Solution(checker)
    result = solution.findEarliestSupported(versions)
    print(result)  # Expected: 7.7.7
    print("Total calls: " + str(checker.getCallCount()))

if __name__ == "__main__":
    test1()
    test2()
    test3()
    test4()
    test5()
    test6()
    test7()
    test8()