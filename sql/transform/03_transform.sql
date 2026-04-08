TRUNCATE TABLE fhir_patient;

INSERT INTO fhir_patient (
    id,
    full_name,
    birth_date,
    gender,
    address,
    telecom,
    marital_status,
    insurance_number,
    nationality
)
SELECT
    encode(sha256(CAST(COALESCE(first_name, '') || COALESCE(last_name, '') || COALESCE(CAST(birth_date AS VARCHAR), '') AS bytea)), 'hex') AS id,
    CONCAT_WS(' ', first_name, last_name) AS full_name,
    birth_date,
    gender,
    CONCAT_WS(', ', address, city, state, zip_code) AS address,
    jsonb_build_object('phone', phone_number, 'email', email) AS telecom,
    marital_status,
    insurance_number,
    nationality
FROM raw_patient;