marks = {
    "Student 1": 85,
    "Student 2": 92,
    "Student 3": 78,
    "Student 4": 88,
    "Student 5": 95
}

average = sum(marks.values()) / len(marks)
highest = max(marks.values())
lowest = min(marks.values())

print("Student Marks:")
for student, mark in marks.items():
    print(student, ":", mark)

print("Average Mark:", average)
print("Highest Mark:", highest)
print("Lowest Mark:", lowest)