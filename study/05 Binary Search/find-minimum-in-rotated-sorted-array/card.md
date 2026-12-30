# Find Minimum in Rotated Sorted Array

- **Section:** 05 Binary Search
- **Type:** Pattern
- **Pattern:** Binary search for the drop in a rotated sorted array

![Two rising runs with one drop. nums[m] = 7 is bigger than nums[r] = 2, so the drop is to the right of m, and everything up to m is ruled out (grey). The minimum is where the drop lands.](diagram.svg)

## Problem

A sorted array of distinct values has been rotated: some of its front was moved to the end, so `[1, 2, 3, 4, 5]` might become `[3, 4, 5, 1, 2]`. Find the smallest value in O(log n) time.

## Generic phrasing

A sorted list has been wrapped around at an unknown point. Find where it wraps.

## Why this pattern fits

A rotated array is two rising runs, and the minimum is where the second run starts, right after the one "drop". Compare the middle value with the value at the right end of the range. If the middle is bigger, the drop must be between them, so the minimum is to the right of the middle. If the middle is smaller, the stretch from the middle to the right end rises without a drop, so the minimum is the middle itself or something to its left.

## Recognise it next time

"Rotated sorted array", or any data that is sorted but starts at an unknown point: a circular list, a sorted ring of IDs, a count of how many times an array was rotated (that count is the minimum's index).

## Solution in words

Keep a range from l to r that always contains the minimum, starting with the whole array. Look at the middle. If it is bigger than the value at r, the minimum is strictly to its right: move l to middle plus 1. Otherwise the middle could be the minimum: move r to the middle, keeping it in the range. Stop when l and r meet; that one position is the minimum.

## Code

```python
class Solution:
    def findMin(self, nums: List[int]) -> int:
        l, r = 0, len(nums) - 1
        while l < r:
            i = (l + r) // 2
            if nums[i] > nums[r]:
                l = i + 1
            else:
                r = i
        return nums[l]
```

## Traps

- **Compare with the right end, not the left.** Your submissions 1 and 2 compared the middle with `nums[0]`, which needs a separate check for an array that is not rotated at all. Comparing with `nums[r]` handles that case for free: in an unrotated array the middle is never bigger than the right end, so r keeps moving left until it reaches index 0.
- **`r = i`, not `r = i - 1`.** When the middle is not bigger than the right end, the middle itself may be the minimum, so it must stay in the range. That is why this loop runs while `l < r`: it shrinks to exactly one candidate instead of checking until nothing is left.
- **Round the middle down.** With `r = i`, the middle must be strictly less than r, or a two-element range would never shrink. `(l + r) // 2` rounds down, so it always is.
- **Sorting is not the answer here.** Your submission 0, `sorted(nums)[0]`, returns the right value. But the problem asks for O(log n), and sorting reads every element, so it is at least O(n).

## Complexity

O(log n) time, O(1) extra space.

## Performance

Sorting (submission 0) takes about 2.6 µs per array of 1,000 numbers. The binary searches (submissions 1 to 3) take about 0.5 µs: 5 times faster. They also allocate 1.6 KB instead of 13.4 KB, because `sorted()` builds a whole new list. Sorting is less slow than you might expect: Python's sort notices that a rotated array is two sorted runs and merges them in one pass, so here it is linear, not n log n. Submission 3 is about 10% faster than 1 and 2, a gap too small to matter.

## Look-alikes

- [Smallest ID in a server ring] **A ring of servers has IDs sorted in increasing order, but the list starts at an unknown server. Find the server with the smallest ID.** It is a rotated sorted array, and the smallest ID sits right after the drop.
- [How far was it rotated?] **Find how many positions a sorted array was rotated by.** The rotation count is the index of the minimum, so it is the same search, returning l instead of nums[l].
