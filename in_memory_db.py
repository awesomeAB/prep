from typing import List

class Table:
    def __init__(self, columnNames):
        self.colIndex = {}
        self.rows = {}
        self.nextId = 0
        for i in range(len(columnNames)):
            self.colIndex[columnNames[i]] = i

class SQLManager:
    def __init__(self):
        self.tables = {}

    def createTable(self, tableName: str, columnNames: List[str]) -> None:
        table = Table(columnNames)
        self.tables[tableName] = table

    def insert(self, tableName: str, values: List[str]) -> None:
        table = self.tables[tableName]
        parsedValues = []
        for value in values:
            parsedValues.append(self.parseValue(value))
        rowId = table.nextId
        table.nextId = table.nextId + 1
        table.rows[rowId] = parsedValues

    def sortValue(self, v):
        if isinstance(v, int):
            return (0, v)   # numbers first, sorted numerically
        return (1, v)       # strings second, sorted lexicographically

    def select(self, tableName: str, conditions: List[List[str]], orderBy: List[str]) -> List[int]:
        table = self.tables[tableName]
        matchingIds = []

        # Filter rows based on conditions
        for rowId, row in table.rows.items():
            matchesAll = True
            for condition in conditions:
                if not self.match(table, row, condition):
                    matchesAll = False
                    break

            if matchesAll:
                matchingIds.append(rowId)

        # Sort if orderBy is specified
        if orderBy:
            matchingIds.sort(
                key=lambda rowId: tuple(
                    self.sortValue(table.rows[rowId][table.colIndex[col]])
                    for col in orderBy
                )
            )

        return matchingIds

    def parseValue(self, s):
        try:
            return int(s)
        except ValueError:
            return s

    def compare(self, a, b):
        a = self.sortValue(a)
        b = self.sortValue(b)

        if a < b:
            return -1
        if a > b:
            return 1
        return 0

    # Check if a row matches a condition
    def match(self, table, row, condition):
        [colName, operator, valueStr] = condition

        colIdx = table.colIndex[colName]
        rowValue = row[colIdx]
        condValue = self.parseValue(valueStr)

        cmp = self.compare(rowValue, condValue)

        if operator == "=":
            return cmp == 0
        elif operator == ">":
            return cmp > 0
        elif operator == "<":
            return cmp < 0
        else:
            return False