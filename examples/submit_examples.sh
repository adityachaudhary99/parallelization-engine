#!/bin/bash
# Example CLI commands for the Parallelization Engine

echo "=== Single Task Submissions ==="

# CPU-intensive: Find primes up to 100,000
python -m cli.submit task src.tasks.cpu_intensive.prime_sieve --args '{"limit": 100000}'

# CPU-intensive: Multiply 500x500 matrices
python -m cli.submit task src.tasks.cpu_intensive.matrix_multiply --args '{"size": 500}'

# I/O-bound: Fetch a URL
python -m cli.submit task src.tasks.io_bound.fetch_url --args '{"url": "https://httpbin.org/get"}'

echo ""
echo "=== Batch Submission from File ==="

# Submit all URLs from sample file
python -m cli.submit file examples/sample_urls.json --task src.tasks.io_bound.fetch_url

echo ""
echo "=== ETL Pipeline (Chained Tasks) ==="

# Run a full extract → transform → load pipeline
python -c "
from src.tasks.chained import run_etl_pipeline
result = run_etl_pipeline('sample_source')
print(f'Pipeline submitted. Task ID: {result.id}')
"

echo ""
echo "=== Batch Processing from CSV ==="

# Process CSV rows in parallel batches
python -c "
from src.tasks.batch import submit_batch_from_file
result = submit_batch_from_file('examples/sample_data.csv', batch_size=5)
print(f'Batch submitted. Task ID: {result.id}')
"
