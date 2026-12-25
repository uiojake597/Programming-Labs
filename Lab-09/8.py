def find_regions(regions_data, cities):
    city_to_region = {}
    for line in regions_data:
        region, cities_str = line.split(':', 1)
        region = region.strip()
        for city in cities_str.split(','):
            city_to_region[city.strip()] = region

    return [city_to_region.get(city, "Не найдено") for city in cities]

regions = []
while True:
    line = input()
    if ':' not in line:
        cities = [line]
        break
    regions.append(line)

while True:
    try:
        city = input()
        if city.strip():
            cities.append(city)
    except EOFError:
        break

for region in find_regions(regions, cities):
    print(region)