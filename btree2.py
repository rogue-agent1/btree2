#!/usr/bin/env python3
"""B-Tree - Balanced multi-way search tree for disk-oriented storage."""
import sys

class BTreeNode:
    def __init__(self, t, leaf=True):
        self.t = t; self.leaf = leaf; self.keys = []; self.children = []

class BTree:
    def __init__(self, t=3): self.root = BTreeNode(t); self.t = t; self.size = 0
    def search(self, key, node=None):
        node = node or self.root; i = 0
        while i < len(node.keys) and key > node.keys[i]: i += 1
        if i < len(node.keys) and key == node.keys[i]: return True
        if node.leaf: return False
        return self.search(key, node.children[i])
    def insert(self, key):
        r = self.root
        if len(r.keys) == 2 * self.t - 1:
            s = BTreeNode(self.t, False); s.children.append(r)
            self._split(s, 0); self.root = s
        self._insert_nonfull(self.root, key); self.size += 1
    def _split(self, parent, i):
        t = self.t; y = parent.children[i]; z = BTreeNode(t, y.leaf)
        parent.keys.insert(i, y.keys[t-1])
        parent.children.insert(i+1, z)
        z.keys = y.keys[t:]; y.keys = y.keys[:t-1]
        if not y.leaf: z.children = y.children[t:]; y.children = y.children[:t]
    def _insert_nonfull(self, node, key):
        i = len(node.keys) - 1
        if node.leaf:
            node.keys.append(None)
            while i >= 0 and key < node.keys[i]: node.keys[i+1] = node.keys[i]; i -= 1
            node.keys[i+1] = key
        else:
            while i >= 0 and key < node.keys[i]: i -= 1
            i += 1
            if len(node.children[i].keys) == 2 * self.t - 1:
                self._split(node, i)
                if key > node.keys[i]: i += 1
            self._insert_nonfull(node.children[i], key)
    def range_query(self, lo, hi):
        result = []; self._range(self.root, lo, hi, result); return result
    def _range(self, node, lo, hi, result):
        for i, key in enumerate(node.keys):
            if not node.leaf and key >= lo: self._range(node.children[i], lo, hi, result)
            if lo <= key <= hi: result.append(key)
        if not node.leaf: self._range(node.children[len(node.keys)], lo, hi, result)
    def height(self):
        h = 0; n = self.root
        while not n.leaf: h += 1; n = n.children[0]
        return h

def main():
    bt = BTree(t=3)
    for x in [10,20,5,6,12,30,7,17,1,3,25,40,35,15]: bt.insert(x)
    print(f"=== B-Tree (t=3, {bt.size} keys, height={bt.height()}) ===")
    print(f"Root keys: {bt.root.keys}")
    print(f"Search 12: {bt.search(12)}, Search 99: {bt.search(99)}")
    print(f"Range [10..30]: {bt.range_query(10, 30)}")

if __name__ == "__main__":
    main()
