def sort_players(players):
    return sorted(players)

players = []
for _ in range(5):
    a, b = input().split()
    players.append((int(b), a))

for height, name in sort_players(players):
    print(f"{height} - {name}")