class Solution:

    # solved myself in under 20 min
    # last submission scored 73ms (beats 54.22%) and 10.5MB (beats 83.07%)
    
    def largestRectangleArea(self, heights: List[int]) -> int:
        maxArea = 0
        stack = [heights]
        while stack:
            arr = stack.pop()
            
            minim = min(arr)
            area = minim * len(arr)
            maxArea = max(area, maxArea)

            # split array wherever minim occurs and add new arrays to stack
            new = []
            for v in arr + [minim]:
                if v != minim:
                    new.append(v)
                elif new:
                    stack.append(new)
                    new = []

        return maxArea