class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        # Cleaner code - Same Algo
        c2i = {}
        l, res = 0, 0

        for r in range(len(s)):
            # update the left ptr to shrink window if a character repeats
            # update not needed if the character lies before the left ptr
            if s[r] in c2i:
                l = max(c2i[s[r]] + 1, l)

            # update index for current character and recalculate longest
            c2i[s[r]] = r
            res = max(res, r - l + 1)

        return res
            
