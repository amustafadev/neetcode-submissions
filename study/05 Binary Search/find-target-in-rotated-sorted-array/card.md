# Search in Rotated Sorted Array

- **Section:** 05 Binary Search
- **Type:** Pattern
- **Pattern:** Find the drop, then binary search the correct half

![Looking for 1. Every value in the right half is at most the last value, 2; every value in the left half is bigger. 1 is at most 2, so only the right half needs searching.](diagram.svg)

## Problem

A sorted array of distinct values has been rotated at an unknown point, for example `[4, 5, 6, 7, 0, 1, 2]`. Return the index of a target value, or -1 if it is not there, in O(log n) time.

## Generic phrasing

Search a sorted list that has been wrapped around at an unknown point.

## Why this pattern fits

The rotation splits the array into two sorted halves. Once you know where the drop is, each half is an ordinary sorted array, and one comparison tells you which half the target belongs to. That turns the problem into two binary searches: one to find the drop, one inside the correct half.

## Recognise it next time

Any search in data that is sorted but starts at an unknown point. If the question asks for the smallest value instead, it is the Find Minimum card.

## Solution in words

First find the pivot, the index of the smallest value, using the Find Minimum search. The left half runs from 0 to just before the pivot, and the right half from the pivot to the end. Every value in the right half is at most the last element, and every value in the left half is bigger than it. So if the target is at most the last element, search the right half; otherwise search the left half. Then run the plain binary search template in that half.

## Code

```python
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        # find pivot
        l, r = 0, len(nums) - 1
        while l < r:
            i = (l + r) // 2
            if nums[i] > nums[r]:
                l = i + 1
            else:
                r = i
        pivot = l

        # binary search in the half the target can be in
        l, r = 0, pivot
        if target <= nums[-1]:
            l, r = pivot, len(nums) - 1

        while l <= r:
            i = (l + r) // 2
            if nums[i] == target:
                return i
            elif nums[i] < target:
                l = i + 1
            else:
                r = i - 1

        return -1
```

## Traps

- **Comparing the target with the last element is what picks the half.** Everything in the right half ends at `nums[-1]` and rises to it, so it is all at most `nums[-1]`. Everything in the left half is bigger than `nums[-1]`. A target equal to `nums[-1]` belongs on the right, hence `<=`.
- **An unrotated array needs no special case.** The pivot search returns 0, so the "right half" is the whole array, and any target that exists passes `target <= nums[-1]`. Your submissions 1 to 7 needed an extra check for a one-element array; submission 8 does not.
- **Do not sort first.** Your submissions 1 and 2 sorted the array, searched it, then shifted the found index back by the rotation count. That gives the right answer, but sorting reads every element, so it is at least O(n) and breaks the O(log n) requirement.
- **A common alternative does it in one pass.** At each middle, at least one side, from l to the middle or from the middle to r, is sorted. Check whether the target falls inside the sorted side's range; if so, search there, otherwise search the other side. It is also O(log n). Your two-search version is easier to get right under pressure, because each search is a loop you already know.

## Complexity

O(log n) time: two binary searches, each O(log n). O(1) extra space.

## Performance

Sorting first (submissions 1 and 2) costs about 2.6 µs per search on 1,000 numbers. Searching the correct half (submissions 3 to 8) costs about 0.9 µs: almost 3 times faster. Submission 8 is about 6% faster than 3 to 7, too small to matter. One more cost of sorting first: `nums.sort()` sorts the caller's array in place, so submissions 1 and 2 change the input they were given.

## Look-alikes

- [Find an ID in a server ring] **A ring of servers has IDs sorted in increasing order, starting at an unknown server. Find the position of the server with ID x.** A rotated sorted array: find where the IDs drop, then search the half whose range can contain x.
- [Shifted array with wrap-around] **A sorted array has been shifted right by an unknown offset, with the overflow wrapping to the front. Find a value's position.** "Shifted with wrap-around" is the same thing as rotated.
