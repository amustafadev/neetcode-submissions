class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        highest = 0
        l, r = 0, 1
        freq = {c:0 for c in s}

        while (r <= len(s)):
            # update char freq
            freq[s[r-1]] += 1

            # get most common
            maxim = max(freq.values())

            # check flips
            if (r - l - maxim) > k:
                freq[s[l]] -= 1
                l += 1
            else:
                highest = max(highest, r - l)

            # increment
            r += 1

        return highest