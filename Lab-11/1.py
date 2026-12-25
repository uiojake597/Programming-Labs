import re

def replace_one(text):
    return re.sub(r'1', 'один', text)

s = input()
print(replace_one(s))