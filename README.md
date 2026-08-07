# Graph Database Cloud Benchmarking

## Overview

This project benchmarks **CognoDB Cloud** against multiple graph database platforms using the same dataset and identical workloads.

The objective is to compare ingestion performance, traversal latency, lookup latency, aggregation performance and concurrent workloads under similar resource constraints.

---

## Databases Tested

- CognoDB Cloud
- Neo4j Aura
- Memgraph
- JanusGraph
- ArangoDB
- Amazon Neptune

---

## Dataset

Movie-Actor Graph Dataset

### Dataset Size

- Movies : 1,000
- Actors : 5,000
- Relationships : 100,000

### Files

```
datasets/
├── movies.csv
├── actors.csv
└── acted_in.csv
```

---

## Project Structure

```
cognodb-benchmark/

├── datasets/
│   ├── movies.csv
│   ├── actors.csv
│   └── acted_in.csv
│
├── results/
│   ├── cognodb_results.csv
│   ├── neo4j_results.csv
│   ├── memgraph_results.csv
│   ├── janusgraph_results.csv
│   ├── arangodb_results.csv
│   └── amazon_neptune_results.csv
│
├── benchmark.py
├── memgraph_benchmark.py
├── generate_acted_in.py
├── requirements.txt
└── README.md
```

---

## Benchmark Metrics

The following metrics were measured.

### Data Loading

- Movie Import Time
- Actor Import Time
- Relationship Import Time

### Query Performance

- Point Lookup
- 1-Hop Traversal
- 2-Hop Traversal
- 3-Hop Traversal
- Aggregation Query

### Latency

- P50 Lookup Latency
- P95 Lookup Latency

### Concurrent Workload

- 10 Concurrent Clients
- 20 Concurrent Clients
- 40 Concurrent Clients

---

## Environment

Language

- Python 3

Database Driver

- Neo4j Python Driver
- GQLAlchemy (Memgraph)

Operating System

- Windows

---

## Running the Benchmark

Install dependencies

```bash
pip install -r requirements.txt
```

Run benchmark

```bash
python benchmark.py
```

Results are automatically stored inside the **results/** folder.

---

## Results

Benchmark results for every database are available in

```
results/
```

Each CSV file contains

- Import Times
- Lookup Latency
- Traversal Latency
- Aggregation Latency
- P50
- P95
- Concurrent Benchmark

---

## Methodology

- Same dataset used across all databases.
- Same benchmark workload executed.
- Same benchmark script used whenever supported.
- Query latency measured in milliseconds.
- Multiple lookup iterations performed for stable latency values.
- Concurrent benchmark executed with multiple client counts.

---

## Repository

This repository contains

- Dataset generation scripts
- Benchmark implementation
- Benchmark results
- Reproducible benchmark code

---

## Future Improvements

- Larger datasets
- More graph databases
- Additional query workloads
- Resource usage comparison
- Visualization dashboards
