import re

def find_colors(text):
    return re.findall(r'#[0-9a-fA-F]{6}', text)

s = input()
print(find_colors(s))