class Solution:
    def buildSchedule(self, totalTask, totalModel, totalHuman, k):
        result = []

        if k == 0 or k > totalTask or totalTask <= 0 or totalModel <= 0 or totalHuman <= 0:
            return result

        
        for human in range(1, totalHuman + 1):
            for task in range(1, k+1):
                model = f"m{(task-1) % totalModel + 1}"
                result.append([f"t{task}", model , f"h{human}"])

        return result
    

    def buildBalancedSchedule(self, totalTask, totalModel, totalHuman, k):
        assignment = []

        if k == 0 or k > totalTask or totalTask <= 0 or totalModel <= 0 or totalHuman <= 0:
            return assignment
        
        for t in range(1, totalTask + 1):
            for h in range(1, totalHuman + 1):
                model = f"m{(t + h - 2) % totalModel + 1}"
                assignment.append([f"t{t}", model, f"h{h}"])
        
        return assignment

        

    # Helper function to check if the schedule is valid
    def isValidSchedule(self, result, totalTask, totalModel, totalHuman, k):
        if result is None:
            return False

        impossible = k > totalTask
        if k > 0 and (totalTask <= 0 or totalModel <= 0 or totalHuman <= 0):
            impossible = True

        if impossible:
            return len(result) == 0

        humanCount = [0] * (totalHuman + 1)
        seenPair = set()

        for assignment in result:
            if assignment is None or len(assignment) != 3:
                return False

            taskId = self.parseIdInRange(assignment[0], "t", totalTask)
            modelId = self.parseIdInRange(assignment[1], "m", totalModel)
            humanId = self.parseIdInRange(assignment[2], "h", totalHuman)
            if taskId == -1 or modelId == -1 or humanId == -1:
                return False

            pairKey = str(taskId) + "#" + str(humanId)
            if pairKey in seenPair:
                return False
            seenPair.add(pairKey)

            humanCount[humanId] = humanCount[humanId] + 1

        for humanId in range(1, totalHuman + 1):
            if humanCount[humanId] < k:
                return False

        return True

    def parseIdInRange(self, value, prefix, maxValue):
        if value is None or not value.startswith(prefix):
            return -1

        numberPart = value[len(prefix):]
        if len(numberPart) == 0:
            return -1

        if not numberPart.isdigit():
            return -1

        id = int(numberPart)
        if id < 1 or id > maxValue:
            return -1

        return id

def test1():
    print("===== Test 1 =====")
    solution = Solution()
    result = solution.buildSchedule(3, 1, 2, 2)
    print(result)
    # One of the possible outputs: [[t1, m1, h1], [t2, m1, h2], [t2, m1, h1], [t3, m1, h2]]
    print(solution.isValidSchedule(result, 3, 1, 2, 2))
    # Expected: true

def test2():
    print("===== Test 2 =====")
    solution = Solution()
    result = solution.buildSchedule(1, 1, 1, 1)
    print(result)
    # One of the possible outputs: [[t1, m1, h1]]
    print(solution.isValidSchedule(result, 1, 1, 1, 1))
    # Expected: true

def test3():
    print("===== Test 3 =====")
    solution = Solution()
    result = solution.buildSchedule(2, 3, 3, 2)
    print(result)
    # One of the possible outputs: [[t1, m1, h1], [t2, m1, h2], [t1, m1, h3], [t2, m1, h1], [t1, m1, h2], [t2, m1, h3]]
    print(solution.isValidSchedule(result, 2, 3, 3, 2))
    # Expected: true

def test4():
    print("===== Test 4 =====")
    solution = Solution()
    result = solution.buildSchedule(4, 2, 2, 4)
    print(result)
    # One of the possible outputs: [[t1, m1, h1], [t2, m1, h2], [t2, m1, h1], [t3, m1, h2], [t3, m1, h1], [t4, m1, h2], [t4, m1, h1], [t1, m1, h2]]
    print(solution.isValidSchedule(result, 4, 2, 2, 4))
    # Expected: true



# Helper function to check if the model assignment is balanced
def isBalancedSchedule(result, totalTask, totalModel, totalHuman, k):
    if result is None:
        return False

    impossible = k > totalTask
    if k > 0 and (totalTask <= 0 or totalModel <= 0 or totalHuman <= 0):
        impossible = True

    if impossible:
        return len(result) == 0

    humanCount = [0] * (totalHuman + 1)
    seenPair = set()

    for assign in result:
        if assign is None or len(assign) != 3:
            return False

        taskId = parseIdInRange(assign[0], "t", totalTask)
        modelId = parseIdInRange(assign[1], "m", totalModel)
        humanId = parseIdInRange(assign[2], "h", totalHuman)
        if taskId == -1 or modelId == -1 or humanId == -1:
            return False

        pairKey = str(taskId) + "#" + str(humanId)
        if pairKey in seenPair:
            return False
        seenPair.add(pairKey)

        humanCount[humanId] += 1

    for humanId in range(1, totalHuman + 1):
        if humanCount[humanId] < k:
            return False

    taskModelCount = [[0] * (totalModel + 1) for _ in range(totalTask + 1)]
    humanModelCount = [[0] * (totalModel + 1) for _ in range(totalHuman + 1)]

    for assign in result:
        taskId = parseIdInRange(assign[0], "t", totalTask)
        modelId = parseIdInRange(assign[1], "m", totalModel)
        humanId = parseIdInRange(assign[2], "h", totalHuman)

        taskModelCount[taskId][modelId] += 1
        humanModelCount[humanId][modelId] += 1

        if not isTaskModelBalanced(taskModelCount, taskId, totalModel):
            return False

        if not isHumanModelBalanced(humanModelCount, humanId, totalModel):
            return False

    return True

def isTaskModelBalanced(taskModelCount, taskId, totalModel):
    minCount = float('inf')
    maxCount = float('-inf')

    for modelId in range(1, totalModel + 1):
        minCount = min(minCount, taskModelCount[taskId][modelId])
        maxCount = max(maxCount, taskModelCount[taskId][modelId])

    return maxCount - minCount <= 1

def isHumanModelBalanced(humanModelCount, humanId, totalModel):
    minCount = float('inf')
    maxCount = float('-inf')

    for modelId in range(1, totalModel + 1):
        minCount = min(minCount, humanModelCount[humanId][modelId])
        maxCount = max(maxCount, humanModelCount[humanId][modelId])

    return maxCount - minCount <= 1

def parseIdInRange(value, prefix, maxValue):
    if value is None or not value.startswith(prefix):
        return -1

    numberPart = value[len(prefix):]
    if not numberPart:
        return -1

    if not numberPart.isdigit():
        return -1

    id = int(numberPart)
    if id < 1 or id > maxValue:
        return -1

    return id

def test6():
    print("===== Test 1 =====")
    result = Solution().buildBalancedSchedule(3, 2, 4, 2)
    print(result)
    # One of the possible outputs: [[t1, m1, h1], [t1, m2, h2], [t2, m1, h3], [t2, m2, h4], [t2, 
    # m2, h1], [t2, m1, h2], [t1, m2, h3], [t1, m1, h4]]
    print(isBalancedSchedule(result, 3, 2, 4, 2))
    # Expected: true

def test7():
    print("===== Test 2 =====")
    result = Solution().buildBalancedSchedule(1, 1, 1, 1)
    print(result)
    # One of the possible outputs: [[t1, m1, h1]]
    print(isBalancedSchedule(result, 1, 1, 1, 1))
    # Expected: true

def test8():
    print("===== Test 3 =====")
    result = Solution().buildBalancedSchedule(3, 1, 3, 2)
    print(result)
    # One of the possible outputs: [[t1, m1, h1], [t2, m1, h2], [t3, m1, h3], [t2, m1, h1], [t3, m1, h2], [t1, m1, h3]]
    print(isBalancedSchedule(result, 3, 1, 3, 2))
    # Expected: true

def test9():
    print("===== Test 4 =====")
    result = Solution().buildBalancedSchedule(4, 3, 2, 2)
    print(result)
    # One of the possible outputs: [[t1, m1, h1], [t1, m2, h2], [t2, m2, h1], [t2, m1, h2]]
    print(isBalancedSchedule(result, 4, 3, 2, 2))
    # Expected: true

def test10():
    print("===== Test 5 =====")
    result = Solution().buildBalancedSchedule(1, 3, 4, 1)
    print(result)
    # One of the possible outputs: [[t1, m1, h1], [t1, m2, h2], [t1, m3, h3], [t1, m1, h4]]
    print(isBalancedSchedule(result, 1, 3, 4, 1))
    # Expected: true

if __name__ == "__main__":
    test1()
    test2()
    test3()
    test4()
    test6()
    test7()
    test8()
    test9()
    test10()