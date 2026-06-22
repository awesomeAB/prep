from typing import List, Optional
from collections import defaultdict

class Solution:
    def rebalance(self, limit: int, input: List[str]) -> List[str]:
        if limit == 0:
            return []
        
        shards =[(s.split(':')[0], int(s.split(':')[1]), int(s.split(':')[2])) for s in input]
        shards.sort(key=lambda s: (s[1], s[2]))

        result, events, last_end = [], defaultdict(int), None
        
        def coverage(x):
            c = 0
            for p in sorted(events):
                if p > x: break
                c += events[p]
            return c
        
        def find_shift(frm, to):
            c = coverage(frm)
            if c < limit: return frm
            for p in sorted(k for k in events if frm < k <= to):
                c += events[p]
                if c < limit: return p
            return to + 1
        
        for idx, start, end in shards:
            # Fill gaps
            if last_end is not None and start > last_end + 1:
                old_end = result[-1][2]
                result[-1][2] = start - 1
                events[old_end + 1] += 1
                if events[old_end + 1] == 0: del events[old_end + 1]
                events[start] -= 1
                last_end = start - 1
            cov = coverage(start)
            if cov >= limit:
                start = find_shift(start, end)
                if start > end: continue
            result.append([idx, start, end])
            events[start] += 1
            events[end + 1] -= 1
            last_end = end if last_end is None else max(last_end, end)

        return [f"{r[0]}:{r[1]}:{r[2]}" for r in result]



class Solution2:
    def rebalance(self, limit: int, shard_strings: List[str]) -> List[str]:
        if limit <= 0 or not shard_strings:
            return []

        shards = []
        for raw in shard_strings:
            shard_id, start, end = raw.split(":")
            shards.append((shard_id, int(start), int(end)))

        shards.sort(key=lambda x: (x[1], x[2]))

        result = []
        delta = defaultdict(int)
        covered_until = None

        def add_event(pos: int, change: int) -> None:
            delta[pos] += change
            if delta[pos] == 0:
                del delta[pos]

        def add_interval(start: int, end: int) -> None:
            add_event(start, +1)
            add_event(end + 1, -1)

        def extend_last_to(new_end: int) -> None:
            last = result[-1]
            old_end = last[2]

            if new_end <= old_end:
                return

            # Move the old "-1" end marker from old_end + 1 to new_end + 1
            add_event(old_end + 1, +1)
            add_event(new_end + 1, -1)

            last[2] = new_end

        def first_available_start(start: int, end: int) -> int:
            """
            Return earliest x in [start, end] where coverage(x) < limit.
            If none exists, return end + 1.
            """
            count = 0
            points = sorted(delta)

            i = 0

            # Compute coverage at `start`
            while i < len(points) and points[i] <= start:
                count += delta[points[i]]
                i += 1

            if count < limit:
                return start

            # Coverage only changes at event points
            while i < len(points) and points[i] <= end:
                count += delta[points[i]]

                if count < limit:
                    return points[i]

                i += 1

            return end + 1

        for shard_id, start, end in shards:
            # Fill gap before processing this shard
            if covered_until is not None and start > covered_until + 1:
                extend_last_to(start - 1)
                covered_until = start - 1

            shifted_start = first_available_start(start, end)

            # Fully eclipsed
            if shifted_start > end:
                continue

            result.append([shard_id, shifted_start, end])
            add_interval(shifted_start, end)

            covered_until = end if covered_until is None else max(covered_until, end)

        return [
            f"{shard_id}:{start}:{end}"
            for shard_id, start, end in result
        ]