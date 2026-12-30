# Binary Search: the pattern

Binary search finds a boundary in a sequence that is ordered in some way, by checking the middle and throwing away the half that cannot hold the answer. Each step halves the range, so n items take about log2(n) steps: 1,000,000 items need about 20 checks.

The sequence does not have to be a sorted array you were given. It only has to split cleanly into two blocks, such as "too small, then big enough" or "too slow, then fast enough". Three of the six problems here search something that is not a plain sorted array: a rotated array, a range of possible answers, and a per-key history.

## The two loop styles

You wrote these rules while solving Time Based Key-Value Store. Here they are with the problems that use each style.

| | `while l <= r` | `while l < r` |
|---|---|---|
| What the loop does | Checks candidates until none are left unchecked (l passes r) | Shrinks the range until exactly one candidate is left (l equals r) |
| Moving the pointers | Always step past the middle: `l = m + 1` or `r = m - 1`, because the middle has been checked | Keep the middle when it could be the answer: `r = m` or `l = m` |
| Rounding the middle | Round down, `m = (l + r) // 2` | Round down with `r = m`; round up, `m = (l + r + 1) // 2`, with `l = m`, or the loop can stop shrinking |
| At the end | Either the answer was returned inside the loop, or you saved the best candidate in a variable as you went | `l` is the single remaining candidate; check it only if the answer might not exist at all |
| Used in | Binary Search, Search a 2D Matrix, Koko Eating Bananas, Time Based Key-Value Store (your final version) | Find Minimum in Rotated Sorted Array, the pivot search in Search in Rotated Sorted Array |

## Questions to ask before writing the loop

1. What do l and r mean, and is the answer guaranteed to be between them?
2. Which elements can I safely throw away after checking the middle?
3. Could the middle itself be the answer? If so, where do I keep it: in the range (`r = m`) or in a saved variable?
4. Does every step make the range smaller? If not, the loop never ends.
5. When the loop ends, do I already know the answer, or do I still need to check it?
