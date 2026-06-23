from typing import List
from collections import defaultdict, deque

class Solution:
    def time_to_full_infection(self, grid: List[List[int]]) -> int:
        """
        Grid values:
        0 = healthy
        1 = infected

        Return the number of days until every cell is infected.
        Return -1 if full infection is impossible.
        """
        
        if not grid or not grid[0]:
            return -1
            
        rows = len(grid)
        cols = len(grid[0])
        
        queue = deque()
        visited = set()
        healthy, day = 0, 0
        
        for i in range(rows):
            for j in range(cols):
                current = grid[i][j]
                
                if current == 0:
                    healthy+=1
                
                elif current == 1:
                    queue.append((i,j))
                    visited.add((i,j))
                    
        if healthy == 0:
            return 0
        
        if not queue:
            return -1
            
        while queue and healthy > 0:
            day += 1
            for _ in range(len(queue)):
                i,j = queue.popleft()
                
                for r,c in [(i, j+1), (i, j-1), (i+1,j), (i-1, j)]:
                    if (0 <= r < rows 
                        and 0 <= c < cols 
                        and (r,c) not in visited):
                        healthy-=1
                        visited.add((r,c))
                        queue.append((r,c))
            
        
        return day if healthy == 0 else -1
    

    def daysToStabilize(self, grid: List[List[int]], threshold: int) -> int:
        if not grid or not grid[0]:
            return 0

        rows = len(grid)
        cols = len(grid[0])
        infected = deque()
        infected_neighbor_count = defaultdict(int) # or [[0]*cols for _ in range(rows)]
        visited = set()
        day = 0

        for i in range(rows):
            for j in range(cols):
                if grid[i][j] == 1:
                    infected.append((i,j))
                    visited.add((i,j))

        if not infected:
            return day
    

        dirs = [(-1, -1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]

        while infected:
            newly_infected = []
            
            for _ in range(len(infected)):
                (i,j) = infected.popleft()

                for (di, dj) in dirs:
                    r,c = i+di, j+dj

                    if (0 <= r < rows and 0 <= c < cols and (r,c) not in visited):
                        infected_neighbor_count[(r,c)] += 1

                        if infected_neighbor_count[(r,c)] >= threshold:
                            visited.add((r,c))
                            newly_infected.append((r,c))

            if not newly_infected:
                break
            
            day += 1
            infected.extend(newly_infected)

        return day

    def daysToStabilizeWithImmunity(self, grid: List[List[int]], threshold: int) -> int:
        if not grid or not grid[0]:
            return 0

        rows = len(grid)
        cols = len(grid[0])

        infected = deque()
        visited = set()
        infected_neighbor_count = [[0]*cols for _ in range(rows)]
        day = 0

        for i in range(rows):
            for j in range(cols):
                if grid[i][j] == 1:
                    infected.append((i,j))
                    visited.add((i,j))

        if not infected:
            return 0

        dirs = [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]

        while infected:
            newly_infected = []

            for _ in range(len(infected)):
                (i,j) = infected.popleft()

                for (di, dj) in dirs:
                    r,c = i+di, j+dj

                    if 0 <= r < rows and 0 <= c < cols and (r,c) not in visited and grid[r][c] != 2:
                        infected_neighbor_count[r][c] += 1

                        if infected_neighbor_count[r][c] >= threshold:
                            visited.add((r,c))
                            newly_infected.append((r,c))
            
            if not newly_infected:
                break
            
            day += 1
            infected.extend(newly_infected)
        
        return day
    
    def daysToFullStabilityWithRecovery(self, grid: List[List[int]], threshold: int, recoveryDays: int) -> int:
        if not grid or not grid[0]:
            return 0

        rows = len(grid)
        cols = len(grid[0])
        infected = set()
        infection_day = {}
        day = 0

        for i in range(rows):
            for j in range(cols):
                if grid[i][j] == 1:
                    infected.add((i,j))
                    infection_day[(i,j)] = day

        if not infected:
            return 0

        dirs = [[-1,-1], [-1,0], [-1,1], [0,-1], [0,1], [1,-1], [1,0], [1,1]]

        while infected:
            counts = defaultdict(int)
            day+=1

            for i,j in infected:
                for [di,dj] in dirs:
                    r,c = i+di, j+dj

                    if 0 <= r < rows and 0 <= c < cols and (r,c) not in infection_day and grid[r][c] == 0:
                        counts[(r,c)] += 1
            
            newly_infected = set()

            for cell, count in counts.items():
                if count >= threshold:
                    newly_infected.add(cell)
                    infection_day[cell] = day

            still_infected = set()
            for cell in infected:
                if day - infection_day[cell] < recoveryDays:
                    still_infected.add(cell)

            infected = still_infected
            infected.update(newly_infected)

        return day


if __name__ == "__main__":
    import unittest


    class TestInfection(unittest.TestCase):
        def setUp(self):
            self.solution = Solution()

        def test_days_to_stabilize_empty_or_no_infection(self):
            self.assertEqual(self.solution.daysToStabilize([], threshold=1), 0)
            self.assertEqual(self.solution.daysToStabilize([[]], threshold=1), 0)
            self.assertEqual(
                self.solution.daysToStabilize(
                    [
                        [0, 0],
                        [0, 0],
                    ],
                    threshold=1,
                ),
                0,
            )

        def test_days_to_stabilize_spreads_from_corner(self):
            grid = [
                [1, 0, 0],
                [0, 0, 0],
                [0, 0, 0],
            ]

            self.assertEqual(self.solution.daysToStabilize(grid, threshold=1), 2)

        def test_days_to_stabilize_requires_multiple_neighbors(self):
            grid = [
                [1, 1, 0],
                [0, 0, 0],
                [0, 0, 0],
            ]

            self.assertEqual(self.solution.daysToStabilize(grid, threshold=2), 3)

        def test_days_to_stabilize_with_immunity_ignores_immune_cells(self):
            grid = [
                [1, 2, 0],
                [2, 2, 0],
                [0, 0, 0],
            ]

            self.assertEqual(
                self.solution.daysToStabilizeWithImmunity(grid, threshold=1),
                0,
            )

        def test_days_to_stabilize_with_immunity_spreads_around_open_cells(self):
            grid = [
                [1, 0, 2],
                [0, 0, 0],
                [2, 0, 0],
            ]

            self.assertEqual(
                self.solution.daysToStabilizeWithImmunity(grid, threshold=1),
                2,
            )

        def test_days_to_full_stability_with_recovery_no_spread(self):
            grid = [[1]]

            self.assertEqual(
                self.solution.daysToFullStabilityWithRecovery(
                    grid,
                    threshold=1,
                    recoveryDays=2,
                ),
                2,
            )

        def test_days_to_full_stability_with_recovery_spread_then_recover(self):
            grid = [[1, 0, 0]]

            self.assertEqual(
                self.solution.daysToFullStabilityWithRecovery(
                    grid,
                    threshold=1,
                    recoveryDays=2,
                ),
                4,
            )


    unittest.main()

