import pandas as pd
import time

class Node:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.child = [None] * 5 #child[0] is none as quadrant 0 does not exist

def compare(A, x, y): #A is root, x,y r coordinates we r inserting

    if A.x == x and A.y == y:
        return 0

    if x >= A.x and y >= A.y: #closed
        return 1

    elif x < A.x and y > A.y: #open 
        return 2

    elif x <= A.x and y <= A.y: #closed
        return 3

    else:
        return 4 #open


def insert(root, x, y):

    if root is None:
        return Node(x, y)

    current = root
    direction = compare(current, x, y)

    while(current.child[direction] is not None): 
            current = current.child[direction]
            direction = compare(current, x, y)

    if direction == 0:
        return root

    current.child[direction] =  Node(x,y) #R[direction] = k
    return root
        
def print_tree(root, level=0):

    if root is None:
        return 

    print("    " * level + str((root.x, root.y)))

    for i in range(1, 5):
        if root.child[i] is not None:
            print("    " * (level + 1) + "Child " + str(i))
            print_tree(root.child[i], level + 2)


df = pd.read_csv("top_50000_coordinates.csv")

root = None

start = time.perf_counter()

for x, y in zip(df["x"], df["y"]):
    root = insert(root, x, y)

end = time.perf_counter()

print("Straightforward Insertion")
print("-------------------------")
print("Total points:", len(df))
print("Insertion time:", round(end - start, 4), "seconds")