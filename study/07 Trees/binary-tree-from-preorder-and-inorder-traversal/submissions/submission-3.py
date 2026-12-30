# Definition for a binary tree node.
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:

    # came up with alogithm myself after chatgpt gave a sample binary tree and its lists
    # best metrics recorded for last submission at 77ms (beats 46.97%) and 10.4MB (beats 45.82%)
    # clear room for improvement, no idea how yet

    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        is_left, root, parent = True, None, None
        in_ptr, length = 0, len(preorder)
        val2node = {}

        for pre_ptr in range(length):
            # create node and add to map
            val = preorder[pre_ptr]
            node = TreeNode(val)
            val2node[val] = node
            
            # add to parent and update parent
            if parent and is_left:
                parent.left = node
            elif parent:
                parent.right = node
            else:
                root = node
            parent = node

            # reset direction
            is_left = True

            # match with inorder list
            if val == inorder[in_ptr]:
                # match means next node must be right node (how inorder list works)
                is_left = False
                del val2node[inorder[in_ptr]]
                
                # increment inorder pointer until it points at a non-existing node
                # any existing node becomes new parent
                in_ptr += 1
                while in_ptr < length and inorder[in_ptr] in val2node:
                    parent = val2node[inorder[in_ptr]]
                    in_ptr += 1
        
        # return
        return root