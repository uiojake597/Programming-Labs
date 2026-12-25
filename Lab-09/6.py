def is_anagram(s1, s2):
    def clean(s):
        return ''.join(c.lower() for c in s if c.isalpha())

    def count(s):
        d = {}
        for c in s:
            d[c] = d.get(c, 0) + 1
        return d

    return count(clean(s1)) == count(clean(s2))

s1 = input()
s2 = input()
print(is_anagram(s1, s2))