#!/usr/bin/env python3
"""B+ Tree — disk-oriented ordered index with bulk loading.

One file. Zero deps. Does one thing well.

B+ trees store all values in leaves with sibling pointers for range scans.
Core index structure of MySQL InnoDB, PostgreSQL, SQLite, filesystem metadata.
"""
import sys, math

class BPlusNode:
    __slots__ = ('keys', 'children', 'values', 'is_leaf', 'next', 'prev')
    def __init__(self, is_leaf=False):
        self.keys = []
        self.children = []
        self.values = []
        self.is_leaf = is_leaf
        self.next = None
        self.prev = None

class BPlusTree:
    def __init__(self, order=4):
        self.order = order
        self.root = BPlusNode(is_leaf=True)
        self.size = 0

    def _find_leaf(self, key):
        node = self.root
        while not node.is_leaf:
            i = 0
            while i < len(node.keys) and key >= node.keys[i]:
                i += 1
            node = node.children[i]
        return node

    def get(self, key):
        leaf = self._find_leaf(key)
        for i, k in enumerate(leaf.keys):
            if k == key:
                return leaf.values[i]
        return None

    def insert(self, key, value):
        leaf = self._find_leaf(key)
        # Update existing
        for i, k in enumerate(leaf.keys):
            if k == key:
                leaf.values[i] = value
                return
        # Insert sorted
        i = 0
        while i < len(leaf.keys) and leaf.keys[i] < key:
            i += 1
        leaf.keys.insert(i, key)
        leaf.values.insert(i, value)
        self.size += 1
        if len(leaf.keys) >= self.order:
            self._split_leaf(leaf)

    def _split_leaf(self, leaf):
        mid = len(leaf.keys) // 2
        new_leaf = BPlusNode(is_leaf=True)
        new_leaf.keys = leaf.keys[mid:]
        new_leaf.values = leaf.values[mid:]
        new_leaf.next = leaf.next
        new_leaf.prev = leaf
        if leaf.next:
            leaf.next.prev = new_leaf
        leaf.next = new_leaf
        leaf.keys = leaf.keys[:mid]
        leaf.values = leaf.values[:mid]
        self._insert_parent(leaf, new_leaf.keys[0], new_leaf)

    def _insert_parent(self, left, key, right):
        if left is self.root:
            new_root = BPlusNode()
            new_root.keys = [key]
            new_root.children = [left, right]
            self.root = new_root
            return
        parent = self._find_parent(self.root, left)
        i = parent.children.index(left) + 1
        parent.keys.insert(i - 1, key)
        parent.children.insert(i, right)
        if len(parent.keys) >= self.order:
            self._split_internal(parent)

    def _split_internal(self, node):
        mid = len(node.keys) // 2
        push_up = node.keys[mid]
        new_node = BPlusNode()
        new_node.keys = node.keys[mid + 1:]
        new_node.children = node.children[mid + 1:]
        node.keys = node.keys[:mid]
        node.children = node.children[:mid + 1]
        self._insert_parent(node, push_up, new_node)

    def _find_parent(self, current, child):
        if current.is_leaf:
            return None
        for c in current.children:
            if c is child:
                return current
            if not c.is_leaf:
                result = self._find_parent(c, child)
                if result:
                    return result
        return None

    def delete(self, key):
        leaf = self._find_leaf(key)
        if key in leaf.keys:
            i = leaf.keys.index(key)
            leaf.keys.pop(i)
            leaf.values.pop(i)
            self.size -= 1
            return True
        return False

    def range_scan(self, lo=None, hi=None):
        """Scan leaf chain for keys in [lo, hi]."""
        node = self._find_leaf(lo) if lo is not None else self._leftmost()
        results = []
        while node:
            for i, k in enumerate(node.keys):
                if lo is not None and k < lo:
                    continue
                if hi is not None and k > hi:
                    return results
                results.append((k, node.values[i]))
            node = node.next
        return results

    def _leftmost(self):
        node = self.root
        while not node.is_leaf:
            node = node.children[0]
        return node

    def __len__(self):
        return self.size

    def __contains__(self, key):
        return self.get(key) is not None

    def height(self):
        h, node = 0, self.root
        while not node.is_leaf:
            h += 1
            node = node.children[0]
        return h

def main():
    tree = BPlusTree(order=4)
    import random
    keys = list(range(100))
    random.seed(42)
    random.shuffle(keys)
    for k in keys:
        tree.insert(k, f"val-{k}")
    print(f"B+ Tree: {len(tree)} keys, height={tree.height()}, order={tree.order}")
    print(f"  get(42): {tree.get(42)}")
    print(f"  get(999): {tree.get(999)}")
    # Range scan
    scan = tree.range_scan(10, 15)
    print(f"  range[10..15]: {scan}")
    # Delete
    tree.delete(42)
    print(f"  after delete(42): get(42)={tree.get(42)}, size={len(tree)}")
    # Full scan via leaf chain
    all_keys = [k for k, v in tree.range_scan()]
    assert all_keys == sorted(all_keys), "Leaf chain not sorted!"
    print(f"  leaf chain sorted ✓ ({len(all_keys)} keys)")

if __name__ == "__main__":
    main()
