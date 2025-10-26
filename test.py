inp = [
    [1, 2, 5],
    [2, 11, 5],
    [12, 4, 5],
    [5, 8, 5],
    [9, 1, 5],
    [2, 9, 6],
    [10, 7, 6],
    [8, 10, 6],
    [11, 2, 6],
    [3, 1, 6],
    [8, 10, 11],
    [11, 3, 11],
    [4, 4, 11],
    [8, 3, 10],
    [1, 8, 4],
    [1, 8, 9],
    [1, 9, 7],
    [1, 7, 3],
    [1, 3, 10],
]

new_list = []

for row in inp:
    new_row = []
    for item in row:
        new_item = item - 1
        new_row.append(new_item)
    new_list.append(new_row)

print(new_list)
