import re

def find_times(text):
    pattern = r'\b(?:[01]\d|2[0-3]):[0-5]\d\b'
    return re.findall(pattern, text)

s = input()
print(find_times(s))