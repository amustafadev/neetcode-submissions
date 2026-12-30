# Binary Search

- **Section:** 05 Binary Search
- **Type:** Template (the base every other card in this section builds on)
- **Pattern:** Binary search on a sorted array

![Looking for 9. The middle value is 7, which is smaller than 9, so the middle and everything left of it are ruled out (grey). Next step: l = m + 1.](diagram.svg)

## Problem

You get a sorted array of distinct integers and a target. Return the target's index, or -1 if it is not in the array. It must run in O(log n) time.

## Generic phrasing

Find a value in a sorted list.

## Why this pattern fits

The list is sorted, so comparing the middle value with the target tells you which half cannot contain it. If the middle is smaller than the target, everything to its left is smaller too. Throw that half away and repeat on the rest.

## Recognise it next time

The input is sorted, and you need to locate something in it. A required time of O(log n) is a strong hint: scanning the list is O(n), and only halving gets to log n.

## Solution in words

Keep a range from l to r of positions that could still hold the target, starting with the whole array. Look at the middle position. If it holds the target, you are done. If the middle value is smaller than the target, the target can only be to the right, so move l just past the middle. Otherwise move r just before the middle. If the range runs out (l passes r), the target is not there.

## Code

```python
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        l, r = 0, len(nums) - 1
        while l <= r:
            i = (r + l) // 2
            val = nums[i]
            if val == target:
                return i
            elif val < target:
                l = i + 1
            else:
                r = i - 1
        return -1
```

## Traps

Your own note on this problem was "points that needed a lot of debugging". Here is why each one matters.

- **Loop while `l <= r`, not `l < r`.** When l equals r, one position is still unchecked. With `l < r` the loop stops before checking it, so searching for 5 in `[5]` returns -1. (Tested.)
- **Step past the middle: `l = i + 1` and `r = i - 1`, not `l = i` or `r = i`.** The middle has just been checked, so it should leave the range. With `l = i`, a two-element range such as `[1, 3]` searching for 3 gets the middle at index 0 every time, so the range never shrinks and the loop never ends. (Tested.)

## Complexity

O(log n) time: each step halves the range. O(1) extra space: just l, r and the middle.

## Performance

Both submissions are the same code, and they run the same: about 0.51 µs per search in 10,000 sorted numbers. That is about 14 halvings per search, since log2(10,000) is about 13.3. The chart is on the Submissions tab.

## Look-alikes

None needed: this is the template itself. The other cards in this section are its disguises.
