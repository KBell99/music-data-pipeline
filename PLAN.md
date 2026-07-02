# Music Classifier Data Pipeline — Implementation Plan

## 1. Source Ingestion

- Pull track metadata from the Jamendo REST API (incremental, paginated) and/or FMA as a one-time bulk download.
- Download raw audio files (MP3) to S3, keyed as `s3://bucket/raw_audio/{source}/{track_id}.mp3`.
- Store raw metadata (JSON/CSV) to an S3 landing zone alongside the audio.

## 2. Load Raw Metadata to Snowflake

- Use `COPY INTO` to load raw metadata from S3 into Snowflake `RAW` schema tables (`raw_jamendo_tracks`, `raw_fma_tracks`).
- Retain source file path, load timestamp, and source identifier as pipeline metadata columns.

## 3. Feature Extraction

- Run a containerized Python job (via `KubernetesPodOperator` in Airflow) over new audio files in S3.
- Compute general-purpose acoustic features per track using `librosa`: MFCCs, spectral centroid, chroma, tempo, zero-crossing rate.
- Write output as Parquet to S3 (`s3://bucket/features/{track_id}.parquet`).
- Load feature Parquet files into Snowflake `RAW` schema via `COPY INTO`.

## 4. dbt Transformations

- Staging models: cast types, rename columns, flatten JSON, deduplicate — one model per raw table.
- Seed file: genre/tag mapping table to harmonize Jamendo and FMA label taxonomies.
- Mart model: join track metadata + audio features into a single wide `track_features_for_training` table.
- Run `dbt test` (nulls, uniqueness, accepted label values) to validate before the table is consumed.

## 5. Airflow Orchestration

- DAG runs on a daily/weekly schedule with tasks in this order:

  Extract metadata → download audio → load raw metadata to Snowflake → run feature extraction job → load features to Snowflake → trigger dbt run + dbt test → validate row counts → export final table

- Feature extraction task uses `KubernetesPodOperator` with higher resource limits than other tasks.
- Snowflake warehouse set to auto-suspend after 60 seconds to minimize compute cost.

## 6. Output

- Final `track_features_for_training` table in Snowflake: one row per track, acoustic feature columns, harmonized label column, source identifier.
- Exported as Parquet from Snowflake to S3 for consumption by the training job.
