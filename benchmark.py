import os
import csv
import time
from concurrent.futures import ThreadPoolExecutor
import statistics

from neo4j import GraphDatabase
from dotenv import load_dotenv


load_dotenv()

driver = GraphDatabase.driver(
    
    os.getenv("COGNODB_URI"),
    auth=(
        os.getenv("COGNODB_USER"),
        os.getenv("COGNODB_PASSWORD")
    )
)

def lookup_query():
    with driver.session() as session:
        start = time.time()

        session.run("""
        MATCH (m:Movie {movieId:1})
        RETURN m
        """).single()

        return (time.time() - start) * 1000

def batch_insert(session, query, rows, batch_size=500):
    for i in range(0, len(rows), batch_size):
        session.run(query, rows=rows[i:i+batch_size])

session = driver.session()

print("✅ Connected Successfully")

session.run("MATCH (n) DETACH DELETE n")

session.run("""
CREATE INDEX movie_id IF NOT EXISTS
FOR (m:Movie)
ON (m.movieId)
""")

session.run("""
CREATE INDEX actor_id IF NOT EXISTS
FOR (a:Actor)
ON (a.actorId)
""")

print("✅ Database Cleaned")
# ---------------- Movies Import ----------------

movies = []

with open("datasets/movies.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for row in reader:
        movies.append({
            "movieId": int(row["movieId"]),
            "title": row["title"],
            "year": int(row["year"]),
            "genre": row["genre"],
            "rating": float(row["rating"])
        })

start = time.time()

batch_insert(session, """
UNWIND $rows AS row
CREATE (:Movie{
    movieId: row.movieId,
    title: row.title,
    year: row.year,
    genre: row.genre,
    rating: row.rating
})
""", movies)

movie_time = time.time() - start

print(f"✅ Movies Imported : {movie_time:.2f} sec")

# ---------------- Actors Import ----------------

actors = []

with open("datasets/actors.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for row in reader:
        actors.append({
            "actorId": int(row["actorId"]),
            "name": row["name"],
            "birthYear": int(row["birthYear"]),
            "gender": row["gender"],
            "nationality": row["nationality"]
        })

start = time.time()

batch_insert(session, """
UNWIND $rows AS row
CREATE (:Actor{
    actorId: row.actorId,
    name: row.name,
    birthYear: row.birthYear,
    gender: row.gender,
    nationality: row.nationality
})
""", actors)

actor_time = time.time() - start

print(f"✅ Actors Imported : {actor_time:.2f} sec")

# ---------------- Relationships Import ----------------

relations = []

with open("datasets/acted_in.csv", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for row in reader:
        relations.append({
            "actorId": int(row["actorId"]),
            "movieId": int(row["movieId"]),
            "role": row["role"]
        })

start = time.time()

batch_insert(session, """
UNWIND $rows AS row

MATCH (a:Actor {actorId: row.actorId})
MATCH (m:Movie {movieId: row.movieId})

CREATE (a)-[:ACTED_IN {
    role: row.role
}]->(m)
""", relations)

relation_time = time.time() - start

print(f"✅ Relationships Imported : {relation_time:.2f} sec")

os.makedirs("results", exist_ok=True)

with open("results/results.csv", "w", newline="") as f:

    writer = csv.writer(f)

    writer.writerow(["Metric", "Value"])

    writer.writerow(["Movies Import Time", movie_time])
    writer.writerow(["Actors Import Time", actor_time])
    writer.writerow(["Relationships Import Time", relation_time])

print("✅ Benchmark Completed")

# ---------------- Lookup ----------------

start = time.time()

session.run("""
MATCH (m:Movie {movieId:1})
RETURN m
""").single()

lookup = (time.time()-start)*1000

print(f"Lookup : {lookup:.2f} ms")

# ---------------- 1 Hop ----------------

start=time.time()

session.run("""
MATCH (a:Actor {actorId:1})-[:ACTED_IN]->(m)
RETURN count(m)
""").single()

hop1=(time.time()-start)*1000

print(f"1 Hop : {hop1:.2f} ms")

# ---------------- 2 Hop ----------------

start=time.time()

session.run("""
MATCH (a:Actor {actorId:1})-[:ACTED_IN]->(:Movie)<-[:ACTED_IN]-(a2)
RETURN count(a2)
""").single()

hop2=(time.time()-start)*1000

print(f"2 Hop : {hop2:.2f} ms")

# ---------------- 3 Hop ----------------

start = time.time()

session.run("""
MATCH (a:Actor {actorId:1})-[:ACTED_IN]->(:Movie)<-[:ACTED_IN]-(:Actor)-[:ACTED_IN]->(:Movie)
RETURN count(*)
""").single()

hop3 = (time.time() - start) * 1000

print(f"3 Hop : {hop3:.2f} ms")

# ---------------- Aggregation ----------------

start=time.time()

session.run("""
MATCH (m:Movie)
RETURN m.genre,count(*)
""").consume()

agg=(time.time()-start)*1000

print(f"Aggregation : {agg:.2f} ms")

import statistics

# ---------------- p50 / p95 Lookup Latency ----------------

lookup_times = []

for _ in range(100):

    start = time.time()

    session.run("""
    MATCH (m:Movie {movieId:1})
    RETURN m
    """).single()

    lookup_times.append((time.time() - start) * 1000)

lookup_times.sort()

p50 = statistics.median(lookup_times)
p95 = lookup_times[int(len(lookup_times) * 0.95)]

print(f"P50 Lookup : {p50:.2f} ms")
print(f"P95 Lookup : {p95:.2f} ms")

os.makedirs("results", exist_ok=True)

with open("results/results.csv", "w", newline="") as f:

    writer = csv.writer(f)

    writer.writerow(["Metric", "Value"])
    writer.writerow(["Movies Import Time", movie_time])
    writer.writerow(["Actors Import Time", actor_time])
    writer.writerow(["Relationships Import Time", relation_time])
    writer.writerow(["Lookup (ms)", lookup])
    writer.writerow(["1 Hop (ms)", hop1])
    writer.writerow(["2 Hop (ms)", hop2])
    writer.writerow(["3 Hop (ms)", hop3])
    writer.writerow(["Aggregation (ms)", agg])
    writer.writerow(["P50 Lookup (ms)", p50])
    writer.writerow(["P95 Lookup (ms)", p95])

print("✅ Results saved")



print("\nRunning 10 Concurrent Clients Benchmark...")

with ThreadPoolExecutor(max_workers=10) as executor:
    results = list(executor.map(lambda _: lookup_query(), range(100)))

avg10 = statistics.mean(results)

print(f"10 Clients Average: {avg10:.2f} ms")

with open("results/results.csv", "a", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["10 Clients Avg (ms)", avg10])
    
    
    print("\nRunning 20 Concurrent Clients Benchmark...")

with ThreadPoolExecutor(max_workers=20) as executor:
    results = list(executor.map(lambda _: lookup_query(), range(100)))

avg20 = statistics.mean(results)

print(f"20 Clients Average: {avg20:.2f} ms")

with open("results/results.csv", "a", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["20 Clients Avg (ms)", avg20])
    
    
    
    
    

print("\nRunning 40 Concurrent Clients Benchmark...")

with ThreadPoolExecutor(max_workers=40) as executor:
    results = list(executor.map(lambda _: lookup_query(), range(100)))

avg40 = statistics.mean(results)

print(f"40 Clients Average: {avg40:.2f} ms")

with open("results/results.csv", "a", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["40 Clients Avg (ms)", avg40])


driver.close()