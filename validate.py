from pyspark.sql import SparkSession

jdbc_options = {
    "url": "jdbc:postgresql://db:5432/patient_db",
    "user": "patient_user",
    "password": "patient_pass",
    "driver": "org.postgresql.Driver",
    "dbtable": "raw_patient"
}

spark = SparkSession.builder \
    .appName("PatientValidation") \
    .config("spark.jars", "/app/drivers/postgresql-42.7.1.jar") \
    .getOrCreate()

# Count from raw_patient
raw_count = spark.read.format("jdbc") \
    .options(**jdbc_options) \
    .option("dbtable", "raw_patient") \
    .load().count()

# Count from fhir_patient
fhir_count = spark.read.format("jdbc") \
    .options(**jdbc_options) \
    .option("dbtable", "fhir_patient") \
    .load().count()

# Compare counts from raw and fhir table
print("\tValidation")
print(f"raw_patient rows: {raw_count}")
print(f"fhir_patient rows: {fhir_count}")
print(f"raw -> fhir_patient: {'Count OK' if raw_count == fhir_count else 'Count NOK'}")

spark.stop()