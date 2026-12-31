class Solution:

    # provided optimal solution in the video
    # do not understand it too well and find it much more complicated than my approach
    # based on last submission, not much better in metrics either
    # scored 72ms (beats 54.32%) and 15.7MB (beats 39.38%)

    def largestRectangleArea(self, heights: List[int]) -> int:
        maxArea = 0
        stack = []
        for i, h in enumerate(heights):
            start = i
            while stack and stack[-1][1] > h:
                index, height = stack.pop()
                maxArea = max(maxArea, height * (i - index))
                start = index
            stack.append((start, h))

        for i, h in stack:
            maxArea = max(maxArea, h * (len(heights) - i))
        return maxArea