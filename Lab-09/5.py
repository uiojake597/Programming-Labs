def course_analysis(students, employees):
    students = set(students)
    employees = set(employees)

    all_people = students | employees
    both = students & employees
    only_students = students - employees
    only_one = students ^ employees

    return all_people, both, only_students, only_one


students = input().split()
employees = input().split()

all_p, both, only_s, xor = course_analysis(students, employees)
print("Все:", *sorted(all_p))
print("И учатся, и работают:", *sorted(both))
print("Только учатся:", *sorted(only_s))
print("Только в одной группе:", *sorted(xor))