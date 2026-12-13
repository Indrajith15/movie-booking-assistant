from movie_tools import search_movies

results = search_movies("science fiction")

print("Search Results:")
print(results)


from movie_tools import search_movies, find_showtimes

# Test 1: Unknown genre
print("Unknown genre:", search_movies("Comedy"))

# Test 2: Empty movie title
try:
    print(find_showtimes(""))
except ValueError as error:
    print("Validation error:", error)

# Test 3: Movie that doesn't exist
print("Unknown movie:", find_showtimes("Titanic"))