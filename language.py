import re
from typing import List

class Node:
    def __init__(self, value_or_tuple):
        if isinstance(value_or_tuple, str):
            # for primitive or generic types
            self.value = value_or_tuple
            self.tuple = None
            self.isTuple = False
        else:
            # for tuple types
            self.value = None
            self.tuple = value_or_tuple
            self.isTuple = True

    def getValue(self):
        return self.value

    def getTuple(self):
        return self.tuple

    def __str__(self):
        if not self.isTuple:
            return self.value
        elif self.tuple:
            return "[" + ",".join(str(p) for p in self.tuple) + "]"

class Function:
    def __init__(self, params, returnType):
        self.params = params
        self.returnType = returnType

    def getParams(self):
        return self.params

    def getReturnType(self):
        return self.returnType

    def __str__(self):
        return f"[{",".join(str(p) for p in self.params)}] -> {str(self.returnType)}"
    


def isGenericNode(node: Node) -> bool:
    return not node.isTuple and node.getValue().startswith("T") and node.getValue()[1:].isdigit()



class Solution:
    @staticmethod
    def inferReturnType(function: Function, params: List[Node]):
        expected_params = function.getParams()

        if len(expected_params) != len(params):
            return None

        bindings = {}

        for expected, actual in zip(expected_params, params):
            if not Solution.bind(expected, actual, bindings):
                return None
            
        return Solution.substitute(function.getReturnType(), bindings)
    
    @staticmethod
    def bind(expected: Node, actual: Node, bindings: dict):
        if isGenericNode(expected):
            name = expected.getValue()

            if name not in bindings:
                bindings[name] = actual
                return True
            
            return str(bindings[name]) == str(actual)
        
        elif not expected.isTuple:
            return not actual.isTuple and str(expected) == str(actual)

        # expected is tuple
        if not actual.isTuple:
            return False

        expected_children = expected.getTuple()
        actual_children = actual.getTuple()

        if len(expected_children) != len(actual_children):
            return False
            
        for expected_child, actual_child in zip(expected_children, actual_children):
            if not Solution.bind(expected_child, actual_child, bindings):
                return False
        
        return True

    @staticmethod
    def clone(node: Node):
        if not node.isTuple:
            return Node(node.getValue())

        return Node([Solution.clone(child) for child in node.getTuple()])


    @staticmethod
    def substitute(node: Node, bindings):
        if isGenericNode(node):
            name = node.getValue()

            if not name in bindings:
                return None

            return Solution.clone(bindings[name])
        
        elif not node.isTuple:
            return Node(node.getValue())

        resolved_children = []

        for child in node.getTuple():
            resolved = Solution.substitute(child, bindings)

            if resolved is None:
                return None

            resolved_children.append(resolved)

        return Node(resolved_children)

    @staticmethod
    def main():
        Solution.test1()
        Solution.test2()
        Solution.test3()
        Solution.test4()
        Solution.test5()
        Solution.test6()

    @staticmethod
    def test1():
        print("===== Test 1 =====")
        # Function: [T1, T2, int, T1] -> [T1, T2].
        # Params: [int, char, int, int]
        func = Function([Node("T1"), Node("T2"), Node("int"), Node("T1")],
                       Node([Node("T1"), Node("T2")]))
        params = [Node("int"), Node("char"), Node("int"), Node("int")]
        result = Solution.inferReturnType(func, params)
        print(result)  # Expected: "[int,char]"

    @staticmethod
    def test2():
        print("\n===== Test 2 =====")
        # Function: [int, T1, [T2, int]] -> T1.
        # Params: [int, [int, char], [float, int]]
        func = Function([Node("int"), Node("T1"),
                        Node([Node("T2"), Node("int")])], Node("T1"))
        params = [Node("int"), Node([Node("int"), Node("char")]),
                 Node([Node("float"), Node("int")])]

        result = Solution.inferReturnType(func, params)
        print(result)  # Expected: "[int,char]"

    @staticmethod
    def test3():
        print("\n===== Test 3 =====")
        # Function: [T1, T2, int, T1] -> [T1, T2].
        # Params: [int, int, int, char]
        func = Function([Node("T1"), Node("T2"), Node("int"), Node("T1")],
                       Node([Node("T1"), Node("T2")]))
        params = [Node("int"), Node("int"), Node("int"), Node("char")]
        result = Solution.inferReturnType(func, params)
        print(result)  # Expected: null

    @staticmethod
    def test4():
        print("\n===== Test 4 =====")
        # Function: [[T1, T2], [T2, T3], T3] -> [T1, [T2, T3]].
        # Params: [[int, char], [char, [float, int]], [float, int]]
        func = Function(
            [Node([Node("T1"), Node("T2")]),
             Node([Node("T2"), Node("T3")]), Node("T3")],
            Node([Node("T1"), Node([Node("T2"), Node("T3")])]))

        params = [Node([Node("int"), Node("char")]),
                 Node([Node("char"), Node([Node("float"), Node("int")])]),
                 Node([Node("float"), Node("int")])]

        result = Solution.inferReturnType(func, params)
        print(result)  # Expected: "[int,[char,[float,int]]]"

    @staticmethod
    def test5():
        print("\n===== Test 5 =====")
        # Function: [int, float] -> char.
        # Params: [int, char]
        func1 = Function([Node("int"), Node("float")], Node("char"))
        params1 = [Node("int"), Node("char")]
        result1 = Solution.inferReturnType(func1, params1)
        print(result1)  # Expected: null

    @staticmethod
    def test6():
        print("\n===== Test 6 =====")
        # Function: [int] -> int.
        # Params: []
        func2 = Function([Node("int")], Node("int"))
        params2 = []
        result2 = Solution.inferReturnType(func2, params2)
        print(result2)  # Expected: null
        print()

if __name__ == "__main__":
    Solution.main()