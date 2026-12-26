# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        if not root:
            return []

        res, layer = [root.val], [root]

        while True:
            nextLayer = []

            for node in layer:
                if node.left:
                    nextLayer.append(node.left)
                if node.right:
                    nextLayer.append(node.right)

            if not nextLayer:
                break

            res.append(nextLayer[-1].val)
            layer = nextLayer

        return res

