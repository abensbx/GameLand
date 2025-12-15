# game = []
# price = []
# date = []
# developer = []
# genre = []
# about = []

# with open('game.txt', 'r') as file:
#     for line in file:
#         game.append(line.rstrip())

# with open('price.txt', 'r') as file:
#     for line in file:
#         price.append(line.rstrip())

# with open('data.txt', 'r', encoding="utf-8") as file:
#     for line in file:
#         date.append(line.rstrip())

# with open('developer.txt', 'r') as file:
#     for line in file:
#         developer.append(line.rstrip())

# with open('жанр.txt', 'r', encoding="utf-8") as file:
#     for line in file:
#         genre.append(line.rstrip())

# with open('about.txt', 'r', encoding="utf-8") as file:
#     for line in file:
#         about.append(line.rstrip())
from datetime import datetime
print(datetime(2023, 10, 25))
print(datetime.now().date())

a = '1 2 3 4 5!'

# print(a)

a = a.replace('2', '').replace('  ', ' ').strip()

# print(a.strip())


# Исходная строка
input_string = "1 12 14 10 100"

# Удаляем число 10 и лишние пробелы
output_string = ' '.join(num for num in input_string.split() if num != '10')

print(output_string)

number = 3.14159
formatted_number = "{:.1f}".format(number)
print(formatted_number)  # Output: 3.1

# game = []
#     price = []
#     date = []
#     developer = []
#     genre = []
#     about = []

#     with open('game.txt', 'r') as file:
#         for line in file:
#             game.append(line.rstrip())

#     with open('price.txt', 'r') as file:
#         for line in file:
#             price.append(line.rstrip())

#     with open('data.txt', 'r', encoding="utf-8") as file:
#         for line in file:
#             date.append(line.rstrip())

#     with open('developer.txt', 'r') as file:
#         for line in file:
#             developer.append(line.rstrip())

#     with open('жанр.txt', 'r', encoding="utf-8") as file:
#         for line in file:
#             genre.append(line.rstrip())

#     with open('about.txt', 'r', encoding="utf-8") as file:
#         for line in file:
#             about.append(line.rstrip())

#     for i in range(150):
#         print(i)
#         new_game = Games(name=game[i], price=price[i], about=about[i], genres=genre[i], release_date=date[i], url_foto='n', developers=developer[i])
#         db.session.add(new_game)
#         db.session.flush()
#         db.session.commit()