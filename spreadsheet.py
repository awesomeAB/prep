class Spreadsheet:
    OPS = ['+', '-', '*', '/']
    
    def __init__(self, ):
        self.sheet = {}

    def setCell(self, cell: str, value: str) -> None:
        self.sheet[cell] = value

    def getCell(self, cell: str) -> float:
        memo = {}
        return self._eval_cell(cell, memo)

    def _eval_cell(self, cell: str, memo: dict) -> float:
        if cell in memo:
            return memo[cell]
        
        value = self.sheet.get(cell, "0")

        if not value.startswith("="):
            result = float(value)
        else:
            exp = value[1:]
            result = self._evaluate(exp, memo)
        
        memo[cell] = result
        return result

    def _evaluate(self, exp: str, memo: dict) -> float:
        for op in self.OPS:
            if op in exp:
                parts = exp.split(op, 1)
                left = self._get_value(parts[0], memo)
                right = self._get_value(parts[1], memo)

                if op == "+": return left + right
                if op == "-": return left - right
                if op == "*": return left * right
                if op == "/": return left / right
        
        raise ValueError("invalid operation")

    def _get_value(self, cell_or_val: str, memo: dict) -> float:
        if cell_or_val[0].isalpha():
            return self._eval_cell(cell_or_val, memo)
        return float(cell_or_val)



import re

class Spreadsheet2:
    OPS = ['+', '-', '*', '/']
    def __init__(self, ):
        self.sheet = {}
        self.deps = {}

    def getCell(self, cell: str) -> float:
        memo = {}
        return self._eval_cell(cell, memo)

    def setCell(self, cell: str, value: str) -> bool:
        if value.startswith("="):
            new_deps = self._get_deps(value[1:])
            if self._has_cycle(cell, new_deps):
                return False
        else:
            new_deps = set()

        self.deps[cell] = new_deps
        self.sheet[cell] = value
        return True

    def _get_deps(self, exp: str):
        return set(re.findall(r'[A-Z][0-9]+' , exp))

    def _has_cycle(self, cell:str, new_deps: set) -> bool:
        def can_reach(cur: str, target:str, visited: set) -> bool:
            if cur == target:
                return True
            
            if cur in visited:
                return False

            visited.add(cur)

            for dep in self.deps.get(cur, set()):
                if can_reach(dep, target, visited):
                    return True
            
            return False

        for dep in new_deps:
            if can_reach(dep, cell, set()):
                return True
        
        return False

    def _eval_cell(self, cell: str, memo: dict) -> float:
        if cell in memo:
            return memo[cell]
        
        value = self.sheet.get(cell, "0")

        if not value.startswith("="):
            result = float(value)
        else:
            exp = value[1:]
            result = self._evaluate(exp, memo)
        
        memo[cell] = result
        return result

    def _evaluate(self, exp: str, memo: dict) -> float:
        for op in self.OPS:
            if op in exp:
                parts = exp.split(op, 1)
                left = self._get_value(parts[0], memo)
                right = self._get_value(parts[1], memo)

                if op == "+": return left + right
                if op == "-": return left - right
                if op == "*": return left * right
                if op == "/": return left / right
        
        raise ValueError("invalid operation")

    def _get_value(self, cell_or_val: str, memo: dict) -> float:
        if cell_or_val[0].isalpha():
            return self._eval_cell(cell_or_val, memo)
        return float(cell_or_val)

