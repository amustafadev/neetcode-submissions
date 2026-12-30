class Solution:

    # solution video suggests the formula
    # water at index i = min(L, R) - height[i] (only +ive values)
    # where L is max height left of index i
    # and R is max height right of index i
    # we can precompute L and R for each index to optimize for time
    
    # creating right array and reversing is apparently faster than direct assignment in reverse
    # last submission scored 101ms (beats 34.4%) and 9.7MB (beats 6.19%)

    def trap(self, height: List[int]) -> int:
        n = len(height)
        if n < 3:
            return 0

        L, left, right = 0, [], []
        for h in height:
            left.append(L)
            right.append(0)
            L = max(h, L)

        R = 0
        for i in range(n):
            right[n - i - 1] = R
            h = height[n - i - 1]
            R = max(h, R)

        total = 0
        for i in range(n):
            L = left[i]
            R = right[i]
            total += max(min(L, R) - height[i], 0)
        return total
            
            

            