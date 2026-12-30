class Solution:

    # solution video suggests the formula
    # water at index i = min(L, R) - height[i] (only +ive values)
    # where L is max height left of index i
    # and R is max height right of index i
    # we can precompute L and R for each index to optimize for time
    # last submission scored 96ms (beats 34.3%) and 9.4MB (beats 22.46%)

    def trap(self, height: List[int]) -> int:
        n = len(height)
        if n < 3:
            return 0

        L, left = 0, []
        for h in height:
            left.append(L)
            L = max(h, L)

        R, right = 0, []
        for i in range(n):
            right.append(R)
            h = height[n - i - 1]
            R = max(h, R)
        right = right[::-1]

        total = 0
        for i in range(n):
            L = left[i]
            R = right[i]
            total += max(min(L, R) - height[i], 0)
        return total
            
            

            