class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        highest = 0
        l, r = 0, 1
        freq = {c:0 for c in s}

        while (r <= len(s)):
            # get window string
            w = s[l:r]

            # update char freq
            freq[s[r-1]] += 1

            # get most common
            top, maxim = None, 0
            for (c, f) in freq.items():
                if f > maxim:
                    maxim = f
                    top = c

            # check flips
            if (r - l - maxim) > k:
                freq[s[l]] -= 1
                l += 1
            else:
                highest = max(highest, r - l)
            # increment
            r += 1

        return highest