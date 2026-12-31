class Solution:

    # solution video suggests the formula
    # water at index i = min(L, R) - height[i] (only +ive values)
    # where L is max height left of index i
    # and R is max height right of index i
    
    # an O(1) space solution is possible by use of 2 pointers
    # it relies on tracking the max L and R values from both ends
    
    # when maxL until left ptr > maxR beyond right ptr
    # you can use right ptr as index i
    # R for index i = maxR. L for index i is unknown. But L[i] >= maxL > maxR
    # so min(L, R) = min(L, maxR) = min(maxL, maxR) = maxR
    # you dont need to know what lies bw left ptr and i and dont need to know L
    # since w = min(L, R) - height[i] and min(L, R) = min(maxL, maxR)
    # vice verca when maxL until left ptr < maxR beyond right ptr
    # and you can use left ptr as index i
    # if maxL == maxR. Move any pointer

    # last submission scored 69ms (beats 83.40%) and 9.4MB (beats 22.48%)

    def trap(self, height: List[int]) -> int:
        total = 0
        L, R = 1, len(height) - 2
        maxL, maxR = height[0], height[-1]

        while L <= R:
            if maxL < maxR:
                total += max(0, maxL - height[L])
                maxL = max(maxL, height[L])
                L += 1
            else:
                total += max(0, maxR - height[R])
                maxR = max(maxR, height[R])
                R -= 1

        return total
            
            

            