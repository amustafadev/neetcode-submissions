# Time Based Key-Value Store

- **Section:** 05 Binary Search
- **Type:** Pattern
- **Pattern:** Binary search for the last entry at or before a time

![One key's history: "bar" at time 1, "baz" at 4, "qux" at 7. Asked for time 5, the entries at or before it are "bar" and "baz", and the answer is the last of them: "baz".](diagram.svg)

## Problem

Design a class with two methods. `set(key, value, timestamp)` stores a value for a key at a given time. `get(key, timestamp)` returns the value that key had at that time: the one set at the latest time at or before `timestamp`, or an empty string if there is none. Timestamps passed to `set` always increase.

## Generic phrasing

Keep each key's history in time order, and answer "what was the value at time t" by finding the last entry at or before t.

## Why this pattern fits

Because `set` is always called with a later time, appending to each key's list keeps that list sorted by time for free. In that list, the entries split into "at or before t" followed by "after t", and the answer is the last entry of the first block. That boundary is a binary search.

## Recognise it next time

"The latest value at or before time t", "the value as of version v", "the most recent price before a given moment". Data arrives in order, and queries ask about a point in that order.

## Solution in words

Store a dictionary from each key to a list of (timestamp, value) pairs, appending on each `set`. For `get`, binary search that key's list. When the middle entry's time is at or before t, it is a valid answer, but a later entry might be too: save its value and search to the right. When it is after t, search to the left. The last value you saved is the answer, or an empty string if nothing qualified.

## Code

```python
class TimeMap:

    def __init__(self):
        self.hashMap = {}

    def set(self, key: str, value: str, timestamp: int) -> None:
        if key not in self.hashMap:
            self.hashMap[key] = []
        self.hashMap[key].append((timestamp, value))

    def get(self, key: str, timestamp: int) -> str:
        res = ""
        arr = self.hashMap.get(key, [])

        l, r = 0, len(arr) - 1
        while l <= r:
            i = (l + r) // 2
            if arr[i][0] <= timestamp:
                res = arr[i][1]
                l = i + 1
            else:
                r = i - 1

        return res
```

## Traps

You solved this three ways: a linear scan (submission 1), a `while l < r` loop (submission 3), and the `while l <= r` loop above (submission 4). The traps are the differences between them.

- **In the `l <= r` style, save the candidate before moving past it.** When the middle entry qualifies, `l = i + 1` throws it out of the range, so its value must already be in `res`. That is your rule "save valid candidates separately".
- **In the `l < r` style, round the middle up.** Submission 3 keeps a qualifying middle in the range with `l = i`. With a rounded-down middle, a two-entry range gets the middle at l every time, so `l = i` changes nothing and the loop never ends. (Tested.) Rounding up, `(l + r + 1) // 2`, puts the middle at r instead, so the range always shrinks.
- **The `l < r` style always ends on one candidate, even when none qualifies.** That is why submission 3 first returns an empty string when the asked-for time is before the key's first entry. The `l <= r` style needs no such check: if nothing qualifies, `res` stays empty.
- **Why not scan?** Submission 1 walks the list until it passes t. It is correct, but each `get` costs O(n) for a key with n entries, and the binary search costs O(log n).

## Complexity

`set`: O(1). `get`: O(log n), where n is the number of entries for that key. Space: O(total number of `set` calls).

## Performance

With one key holding 10,000 entries, your linear scan (submission 1) averages about 3.4 µs per call, against about 0.09 µs for the binary searches (submissions 3 and 4): about 37 times slower. The averages cover 10,000 sets and 1,000 gets, and the whole gap is in get: a scan reads up to 10,000 entries per lookup, binary search about 14. Submissions 3 and 4 run the same, so the two loop styles cost the same. All three use about 590 KB, which is the stored history itself.

## Look-alikes

- [Stock price at time t] **Trades for a stock arrive in time order. Answer queries for "the price at time t".** Each trade is a (time, price) entry in a sorted list, and the price at t is the last trade at or before t.
- [Snapshot array] **An array supports setting values and taking numbered snapshots. Return the value at an index as of snapshot s.** Each index keeps a list of (snapshot number, value) changes, and the answer is the last change at or before s.
- [Config value as of a time] **A config store keeps every change with its commit time. Return a setting's value as of a given time.** A per-setting history in time order, with the same last-entry-at-or-before search.
