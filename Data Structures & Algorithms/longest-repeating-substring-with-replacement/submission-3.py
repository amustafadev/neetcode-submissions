class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        l, r, longest = 0, 1, 0
        freq = {c:0 for c in s}

        while r <= len(s):
            # update character freq
            freq[s[r-1]] += 1

            # get count of most common character
            maxim = max(freq.values())

            # check flip count
            flips = r - l - maxim

            # if flip count is more than k shrink window
            if flips > k:
                freq[s[l]] -= 1
                l += 1
            # else update longest window length
            else:
                longest = max(longest, r - l)

            # increment window
            r += 1

        # return
        return longest