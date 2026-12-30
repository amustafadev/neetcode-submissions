class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        length = len(s1)
        if length > len(s2):
            return False

        target = sorted(s1)
        for i in range(len(s2) - length + 1):
            if sorted(s2[i:i+length]) == target:
                return True

        return False