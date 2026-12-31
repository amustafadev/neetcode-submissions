class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        maxArea = 0
        stack = [heights]
        while stack:
            arr = stack.pop()
            
            minim = min(arr)
            area = minim * len(arr)
            maxArea = max(area, maxArea)

            new = []
            for v in arr + [minim]:
                if v != minim:
                    new.append(v)
                elif new:
                    stack.append(new)
                    new = []

        return maxArea