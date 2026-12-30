# Koko Eating Bananas

- **Section:** 05 Binary Search
- **Type:** Pattern
- **Pattern:** Binary search on the answer

![piles = [3, 6, 7, 11], h = 8, and the hours Koko needs at each speed. Speeds 1 to 3 need more than 8 hours. From 4 up, every speed fits, so the answer is the first one that does: 4.](diagram.svg)

## Problem

Koko has piles of bananas and h hours. Each hour she picks one pile and eats up to k bananas from it. A pile with fewer than k bananas left still uses up the whole hour. Find the smallest k that lets her finish every pile within h hours. (h is never smaller than the number of piles.)

## Generic phrasing

Find the smallest number in a range that passes a yes/no test, where every number above a passing number also passes.

## Why this pattern fits

If Koko can finish at speed k, she can also finish at any faster speed. So the speeds from 1 to the largest pile split into a "too slow" block followed by a "fast enough" block, and the answer is the first speed in the second block. Finding that boundary is binary search, even though the input contains no sorted array: you are searching the range of possible answers.

## Recognise it next time

The question asks for a minimum or maximum value. Testing one candidate value is easy (here, add up the hours at speed k), but working out the answer directly is hard. And making the value bigger only ever helps, or only ever hurts.

## Solution in words

Search speeds from 1 up to the largest pile. At the largest pile's speed, every pile takes exactly one hour, and h is never smaller than the number of piles, so that speed always works. Try the middle speed and add up the hours it needs. If she finishes in time, a slower speed might work too, so search the slower half. If she does not, search the faster half.

## Code

```python
class Solution:
    def minEatingSpeed(self, piles: List[int], h: int) -> int:
        l, r = 1, max(piles)
        while l <= r:
            k = (l + r) // 2

            time = 0
            for pile in piles:
                time += -(-pile // k)

            if time <= h:
                r = k - 1
            else:
                l = k + 1

        return l
```

## Traps

- **Hours per pile round up, not down.** A pile of 10 at speed 3 takes 4 hours, not 3, because the last banana still uses a full hour. Your code rounds up with `-(-pile // k)`: negating, floor-dividing and negating again is the same as ceiling division, without importing `math`.
- **Return l, not the last speed you tried.** Your loop runs while `l <= r`, and every step removes the speed it just tested: `r = k - 1` when k works, `l = k + 1` when it does not. So l only ever steps past speeds that failed, and r only ever drops below speeds that worked. When the range runs out, l sits on the slowest speed that worked.

## Complexity

O(n log m) time, where n is the number of piles and m is the largest pile: about log2(m) guesses, and each guess adds up hours over all n piles. O(1) extra space.

## Performance

Submissions 4 and 5 are the same algorithm and run the same: about 5 ms per call on 10,000 piles. Each call makes about 30 guesses (log2 of the largest pile, 10^9) and adds up all 10,000 piles for each one, which is why it is slower than the other cards' searches. Submission 4 still prints a debug line on every guess. At about 30 lines per call that costs nothing measurable here, but it is debug output to remove before submitting.

## Look-alikes

- [Ship packages within D days] **Packages must ship in their given order within D days. One ship sails per day and carries up to C weight. Find the smallest C.** If capacity C is enough, any bigger capacity is too. Test one C by filling each day's ship in order and counting the days.
- [Split an array, smallest largest sum] **Split an array into k contiguous parts so that the largest part's sum is as small as possible.** Guess a limit S for the largest sum. Test it by cutting greedily whenever a part would exceed S, then count the parts. A bigger S never needs more parts.
- [Bouquets: first possible day] **Flower i blooms on day bloom[i]. A bouquet needs k adjacent bloomed flowers. Find the first day you can make m bouquets.** Waiting longer only adds bloomed flowers, so the days split into "not yet" and "possible". Test one day by counting runs of bloomed flowers.
