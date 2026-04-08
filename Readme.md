# Patient Data Pipeline

This project ingests a patient CSV file into a PostgreSQL database and transforms it into FHIR Patient table.

## Stack

- **PostgreSQL 16** — local database
- **Apache Spark (PySpark)** — engine for data ingestion
- **Docker** — containerized environment
- **SQL** - for data transformation

## Project Structure

```
promptly-diogo_castro-exercise/
├── data/
│   └── patient_data.csv
├── drivers/
│   └── postgresql-42.7.1.jar
├── sql/
│   ├── init/
│   │   ├── 01_raw_patient.sql    # creates raw_patient table
│   │   └── 02_fhir_patient.sql   # creates fhir_patient table
│   └── transform/
│       └── 03_transform.sql      # transforms raw_patient into fhir_patient
├── docker-compose.yml
├── ingest.py                     # Python script for ingesting the data
├── Readme.md
└── validate.py                   # Python script for validating counts

```

## Prerequisites

- Docker Desktop installed and running

## Steps to Run

### 1. Pull Docker images

```bash
docker compose pull
```

This command will pull the Postgres and Spark images

### 2. Start the database

```bash
docker compose up db -d
```

This will automatically create both `raw_patient` and `fhir_patient` tables on first startup.

### 3. Validate the tables

Connect to the database:

```bash
docker exec -it patient_db psql -U patient_user -d patient_db
```

Inside psql:

```sql
\dt                         -- list all tables
\d raw_patient              -- describe raw_patient table
\d fhir_patient             -- describe fhir_patient table
\q                          -- exit
```

### 4. Run the ingestion

```bash
docker compose run spark
```

This reads `data/patient_data.csv` and loads it into the `raw_patient` table.
There was a data quality fix on the `blood_type` column, mapping `Unknown` values to `NULL` using PySpark. Additionally, a explicit schema was defined using `StructType` to ensure `zip_code` is read as a string and preserves leading zeros (e.g. `02108`), avoiding incorrect type inference.

### 5. Run the transformation

```bash
docker exec -it patient_db psql -U patient_user -d patient_db -f /transform/03_transform.sql
```

This transforms the data from `raw_patient` into `fhir_patient` table.

### 6. Validate the results

```bash
docker exec -it patient_db psql -U patient_user -d patient_db
```

```sql
SELECT * FROM raw_patient;
SELECT * FROM fhir_patient;
```

### 7. Validate PostgreSQL tables

```bash
docker compose run spark /opt/spark/bin/spark-submit --jars /app/drivers/postgresql-42.7.1.jar /app/validate.py
```

Validate counts from `raw_patient` and `fhir_patient` tables

## Reset

To start fresh and re-run the full pipeline:

```bash
docker compose down -v
```

This removes the database volume so all data is cleared and tables are recreated on the next `docker compose up db -d`.