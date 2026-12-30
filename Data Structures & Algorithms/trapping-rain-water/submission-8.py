class Solution:

    # last submission 221ms (beats 0.32%) and 9.7MB (beats 6.19%)
    def trap(self, height: List[int]) -> int:
        # initialise pointers
        p1 = 0
        while p1 < len(height) - 1 and height[p1] <= height[p1 + 1]:
            p1 += 1

        p2 = p1 + 1
        if p2 >= len(height) - 1:
            return 0

        # trap water
        water = [0] * len(height)
        while p2 < len(height):
            if height[p2] > height[p2 - 1]:

                for i, h in enumerate(height[p1 + 1:p2]):
                    capacity = min(height[p1], height[p2]) - h
                    water[p1 + 1 + i] = max(water[p1 + 1 + i], capacity)

                if height[p2] >= height[p1]:
                    p1 = p2

            p2 += 1

        # return
        return sum(water)

            
            

            