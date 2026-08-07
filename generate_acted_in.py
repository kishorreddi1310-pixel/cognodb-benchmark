import csv
import random

# Configuration
NUM_MOVIES = 1000
NUM_ACTORS = 5000
NUM_RELATIONSHIPS = 100000

random.seed(42)

used = set()

with open("acted_in.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["actorId", "movieId", "role"])

    while len(used) < NUM_RELATIONSHIPS:
        actor_id = random.randint(1, NUM_ACTORS)
        movie_id = random.randint(1, NUM_MOVIES)

        # Avoid duplicate actor-movie pairs
        if (actor_id, movie_id) in used:
            continue

        used.add((actor_id, movie_id))

        role = f"Character_{random.randint(1, 50000)}"

        writer.writerow([actor_id, movie_id, role])

print("✅ acted_in.csv generated successfully!")
print(f"Relationships: {NUM_RELATIONSHIPS}")