from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when
from pyspark.sql.types import StructType, StructField, StringType, DateType

jdbc_options = {
    "url": "jdbc:postgresql://db:5432/patient_db",
    "user": "patient_user",
    "password": "patient_pass",
    "driver": "org.postgresql.Driver",
    "dbtable": "raw_patient"
}

spark = SparkSession.builder \
    .appName("PatientIngestion") \
    .config("spark.jars", "/app/drivers/postgresql-42.7.1.jar") \
    .getOrCreate()

# It was parsed a schema to ensure not data loss (zipcode for example that started with 0)
schema = StructType([
    StructField("first_name", StringType()),
    StructField("last_name", StringType()),
    StructField("birth_date", DateType()),
    StructField("gender", StringType()),
    StructField("address", StringType()),
    StructField("city", StringType()),
    StructField("state", StringType()),
    StructField("zip_code", StringType()),
    StructField("phone_number", StringType()),
    StructField("email", StringType()),
    StructField("emergency_contact_name", StringType()),
    StructField("emergency_contact_phone", StringType()),
    StructField("blood_type", StringType()),
    StructField("insurance_provider", StringType()),
    StructField("insurance_number", StringType()),
    StructField("marital_status", StringType()),
    StructField("preferred_language", StringType()),
    StructField("nationality", StringType()),
    StructField("allergies", StringType()),
    StructField("last_visit_date", DateType()),
])

# Read file and replace "Unknown" with null
df = spark.read.csv("/app/data/patient.csv", header=True, schema=schema)
final_df = df.withColumn("blood_type", when(col("blood_type") == "Unknown", None).otherwise(col("blood_type")))

# Write to raw table
final_df.write \
    .format("jdbc") \
    .options(**jdbc_options) \
    .mode("append") \
    .save()

df_count = final_df.count()

raw_df = spark.read.format("jdbc") \
    .options(**jdbc_options) \
    .load()

raw_count = raw_df.count()

# Validate counts from file and raw table
print("\tValidation")
print(f"File rows: {df_count}")
print(f"Raw table rows: {raw_count}")
print(f"\nFile -> raw_patient: {'Count OK' if df_count == raw_count else 'Count NOK'}")

spark.stop()