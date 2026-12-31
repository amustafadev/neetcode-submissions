class Solution:
    def findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float:
        nums = sorted(nums1 + nums2)
        l = len(nums)
        i = l // 2
        if l % 2 == 0:
            return (nums[i - 1] + nums[i]) / 2
        else:
            return nums[i]