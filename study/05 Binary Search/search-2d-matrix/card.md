# Search a 2D Matrix

- **Section:** 05 Binary Search
- **Type:** Pattern
- **Pattern:** Binary search on a sorted list stored in rows

![Read row by row, the matrix is one sorted list. Position k = 4 in that list is row 4 // 3 = 1, column 4 % 3 = 1: the value 9.](diagram.svg)

## Problem

You get an m by n matrix. Each row is sorted left to right, and each row's first value is bigger than the previous row's last value. Return true if a target value is in the matrix.

## Generic phrasing

Find a value in a sorted list that has been cut into equal-length rows.

## Why this pattern fits

Read row by row, the whole matrix is one sorted list of m times n values. Position k in that list sits at row `k // n`, column `k % n`. So you can run one ordinary binary search over positions 0 to m times n minus 1, and turn each middle position into a row and column when you read it.

## Recognise it next time

A grid that is sorted "in reading order": each row carries on from where the previous row ended. Be careful with the similar-looking grid where rows and columns are each sorted but rows overlap (a row can start below the previous row's end). Then the matrix is not one sorted list, and this trick does not work.

## Solution in words

Your solution scans rows from the top until it finds the first row whose last value is at least the target, then binary searches inside that row. That is correct. The faster version treats the matrix as one list: l starts at 0, r at m times n minus 1, and each middle position k is read as `matrix[k // n][k % n]`. The rest is the plain binary search template.

## Code

Your submission (scan rows, then binary search one row):

```python
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        for i in range(len(matrix)):
            if target <= matrix[i][-1]:
                row = matrix[i]
                l, r = 0, len(row) - 1
                while l <= r:
                    i = (l + r) // 2
                    val = row[i]
                    if val == target:
                        return True
                    elif val < target:
                        l = i + 1
                    else:
                        r = i - 1
        return False
```

One binary search over the whole matrix (not yet submitted; tested on 3,000 random matrices):

```python
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        rows, cols = len(matrix), len(matrix[0])
        l, r = 0, rows * cols - 1
        while l <= r:
            m = (l + r) // 2
            val = matrix[m // cols][m % cols]
            if val == target:
                return True
            elif val < target:
                l = m + 1
            else:
                r = m - 1
        return False
```

## Traps

- **Your version does not stop after the right row.** Once it finds the first row whose last value is at least the target, that is the only row the target can be in. If the target is not there, the loop carries on, and every later row also passes `target <= row[-1]`, so it binary searches all of them too. Searching a 100-row matrix for a missing value searched all 100 rows. (Tested.) Return False right after searching that first row.
- **The inner loop reuses the name `i`.** It works only because Python's `for` loop resets `i` from `range` at the start of each pass. Use a different name, such as `m`, so the code does not depend on that.

## Complexity

Your version: O(m + log n) when the target exists, O(m log n) in the worst case because of the trap above. Single search: O(log(m times n)) time. Both use O(1) extra space.

## Performance

Your submission takes about 3.5 µs per search on a 100 by 100 matrix. The single-search version on this card, not yet submitted, takes about 0.7 µs on the same inputs and returns the same answers: 5 times faster. The gap is the row scan. Your loop walks down the rows to find the right one, and for a missing target it then binary searches every later row too. The single search takes about 14 steps in total.

## Look-alikes

- [Sorted log split into pages] **A long sorted log is stored in pages of exactly 500 lines each. Find out whether a given timestamp appears in it.** The pages are rows of a sorted list. Position k is page `k // 500`, line `k % 500`, so one binary search covers the whole log.
- [K-th smallest in a sorted grid] **A sorted list of n times n numbers is laid out in a square grid in reading order. Find the k-th smallest value.** The k-th smallest is just position k minus 1 in the flattened list: row `(k - 1) // n`, column `(k - 1) % n`. No search is needed, only the index conversion.
