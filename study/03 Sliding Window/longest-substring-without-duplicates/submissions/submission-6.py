class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        if not s:
            return 0

        charToIndex = {s[0]: 0}
        l, r, longest = 0, 1, 1
        while r < len(s):
            c = s[r]
            if c in charToIndex and charToIndex[c] >= l:
                l = charToIndex[c] + 1
            else:
                print(c)
                longest = max(longest, r - l + 1)
            charToIndex[c] = r
            r += 1
        return longest
            
