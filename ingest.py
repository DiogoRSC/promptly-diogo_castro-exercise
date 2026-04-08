from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when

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

# Read file and replace "Unknown" with null
df = spark.read.csv("/app/data/patient.csv", header=True, inferSchema=True)
final_df = df.withColumn("blood_type", when(col("blood_type") == "Unknown", None).otherwise(col("blood_type")))

# Write to raw table
final_df.write \
    .format("jdbc") \
    .options(**jdbc_options) \
    .mode("overwrite") \
    .save()

final_df.show()
df_count = final_df.count()

raw_df = spark.read.format("jdbc") \
    .options(**jdbc_options) \
    .load()

# Validate counts from file and raw table
print("\tValidation")
print(f"File rows: {df_count}")
print(f"Raw table rows: {raw_df.count()}")
print(f"\nFile -> raw_patient: {'Count OK' if df_count == raw_df.count() else 'Count NOK'}")

spark.stop()