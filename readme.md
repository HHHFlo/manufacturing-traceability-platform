# Manufacturing Traceability and Quality Intelligence Platform

### End-to-End Data Engineering Project

**Python | PostgreSQL | Docker | Apache Airflow | PySpark | Parquet | Streamlit**

A containerized data engineering platform that connects manufacturing process data with dimensional quality inspection results through a common Product ID.

The project demonstrates how production traceability, data quality validation, workflow orchestration, and statistical quality analysis can be combined into a single analytical platform.

---

## 1. Project Overview

In modern manufacturing environments, production and quality inspection data are often stored in separate systems.

Manufacturing Execution Systems (MES) collect machine and process parameters, while Coordinate Measuring Machines (CMM) and Computer-Aided Quality (CAQ) systems manage dimensional inspection results.

When a quality issue occurs, engineers frequently need to manually collect and correlate information from multiple systems.

**The goal of this project is to demonstrate how these separate data sources can be integrated into a centralized traceability platform.**

The solution simulates a manufacturing environment using:

- Production data based on the AI4I 2020 Predictive Maintenance Dataset
- Synthetic dimensional inspection data representing a CMM process
- A shared Product ID connecting manufacturing and inspection records
- An automated data pipeline using Apache Airflow and PySpark
- A Bronze, Silver, and Gold data architecture
- Interactive analytical dashboards built with Streamlit

The result is a proof of concept that enables engineers to investigate manufacturing and quality information through a unified interface.

---

## 2. Business Problem

In industrial manufacturing, production and inspection systems often operate independently.

A typical manufacturing environment contains:

| System | Information |
|--------|-------------|
| MES | Production events and process parameters |
| Manufacturing machines | Operating conditions and machine status |
| CMM | Dimensional inspection measurements |
| CAQ | Quality documentation and inspection results |

When a defective component is reported, a quality engineer must investigate questions such as:

- Which machine produced the component?
- Under which process conditions was it manufactured?
- What was the tool wear during production?
- Which dimensional characteristics were outside tolerance?
- Are similar deviations occurring on other machines?
- Is there a relationship between process parameters and quality results?

Without integrated data, these investigations may require manually searching multiple databases, measurement files, and reports.

### Proposed Solution

The platform automatically combines manufacturing and inspection data using a shared Product ID.

This creates a unified analytical view that supports:

- Product-level traceability
- Faster access to relevant manufacturing information
- Quality monitoring
- Root-cause investigations
- Statistical process analysis
- Data-driven decision-making

---

## 3. Stakeholder and Use Case

### Lisa Schneider: Manufacturing Quality Investigator

Lisa Schneider is a fictional stakeholder representing a quality engineer at an automotive supplier.

When a customer reports a defective component, she receives a Product ID and needs to reconstruct its manufacturing and inspection history.

Her investigation requires information about:

1. Manufacturing machine
2. Production timestamp
3. Process parameters
4. Tool wear
5. Dimensional inspection results
6. Quality status

### Example Investigation

A customer reports a dimensional deviation on product `L56162`.

Lisa opens the Traceability Search dashboard and enters the Product ID.

The platform retrieves the available manufacturing and inspection information from the processed data.

She can then examine the component's production parameters, inspection results, and related quality trends.

The objective is to replace manual data correlation with a structured, searchable analytical workflow.

---

## 4. System Architecture

The platform consists of several containerized services managed through Docker Compose.

### Data Generation

**Manufacturing Simulator**

- Reads production records derived from the AI4I dataset
- Simulates manufacturing events
- Assigns manufacturing machines and timestamps
- Stores production events in PostgreSQL

**CMM Simulator**

- Simulates dimensional inspections
- Generates structured JSON measurement files
- Applies nominal values and tolerance limits
- Produces PASS/FAIL inspection results

### Data Processing

Apache Airflow orchestrates the data pipeline.

PySpark processes the manufacturing and inspection data through a Medallion Architecture.

### Data Consumption

The processed Gold datasets are consumed by a Streamlit dashboard.

### Data Flow

**Manufacturing source**

AI4I Dataset → Manufacturing Simulator → PostgreSQL

**Inspection source**

CMM Simulator → JSON Measurement Files

**Data pipeline**

PostgreSQL + JSON Files → Bronze → Silver → Gold

**Analytics**

Gold Layer → Streamlit Dashboard

Apache Airflow coordinates the processing steps and their dependencies.

Docker Compose manages the containerized services.

---

## 5. Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Programming | Python | Simulation and application logic |
| Database | PostgreSQL | Manufacturing event storage |
| Containerization | Docker | Isolated services |
| Service Management | Docker Compose | Multi-container environment |
| Workflow Orchestration | Apache Airflow | Pipeline scheduling and monitoring |
| Data Processing | Apache Spark / PySpark | Data transformation and aggregation |
| Data Storage | Apache Parquet | Columnar storage |
| Data Architecture | Bronze / Silver / Gold | Structured data processing |
| Dashboard | Streamlit | Interactive analytics |
| Data Analysis | Pandas | Data manipulation |
| Version Control | Git / GitHub | Source code management |

The platform is designed as a local, containerized proof of concept.

---

## 6. Data Sources

### 6.1 Manufacturing Data

Production data is based on the:

**AI4I 2020 Predictive Maintenance Dataset**

Source:
https://archive.ics.uci.edu/dataset/601/ai4i+2020+predictive+maintenance+dataset

The dataset contains approximately 10,000 records and includes:

| Attribute | Description |
|-----------|-------------|
| Product ID | Product identifier |
| Product Type | L, M, H |
| Air Temperature | Ambient temperature |
| Process Temperature | Process temperature |
| Rotational Speed | Machine speed |
| Torque | Machine torque |
| Tool Wear | Tool wear indicator |
| Machine Failure | Failure indicator |

The manufacturing simulator uses these records as the basis for simulated production events.

Additional information, such as machine assignments and production timestamps, is generated by the simulation.

### 6.2 Quality Inspection Data

The AI4I dataset does not contain dimensional CMM measurements.

Therefore, dimensional inspection data is generated synthetically.

The simulation includes four quality characteristics:

- Inner Diameter
- Outer Diameter
- Flatness
- Thickness

Each characteristic contains:

- Nominal value
- Lower specification limit (where applicable)
- Upper specification limit
- Actual measured value
- PASS/FAIL result

The simulated measurements incorporate predefined relationships between selected manufacturing parameters and dimensional deviations.

These relationships are assumptions of the simulation, not experimentally verified manufacturing relationships.

### Inspection Strategy

The simulation uses a sampling strategy in which approximately every tenth manufactured component is inspected.

Consequently, not every manufactured product has a corresponding inspection record.

This distinction is preserved in the traceability data.

---

## 7. Data Engineering Pipeline

The data pipeline follows a Medallion Architecture consisting of Bronze, Silver, and Gold layers.

### 7.1 Bronze Layer: Raw Data

The Bronze layer stores source data in Parquet format.

Manufacturing and inspection records are ingested separately.

**Manufacturing**

PostgreSQL → Parquet

**Inspection**

JSON Measurement Files → Parquet

The purpose of Bronze is to preserve the ingested data before applying business validation and transformation rules.

### 7.2 Silver Layer: Validated Data

The Silver layer performs data cleaning, standardization, and validation.

#### Manufacturing Validation

- Required field validation
- Product ID validation
- Machine ID validation
- Product type validation
- Data type standardization
- Schema consistency checks

#### Inspection Validation

- Required measurement fields
- Data type validation
- Plausibility checks
- Tolerance validation
- PASS/FAIL consistency
- Product ID validation

Invalid records can be separated into quarantine datasets for investigation.

### 7.3 Traceability Join

The central transformation connects manufacturing records with inspection results.

**Join Key: `product_id`**

The traceability dataset combines:

- Product identification
- Machine assignment
- Production timestamp
- Process parameters
- Tool wear
- Inspection measurements
- Inspection results

A left join preserves manufacturing records even when no inspection result is available.

This is important because the CMM simulator performs sample inspections rather than measuring every component.

### 7.4 Gold Layer: Analytics-Ready Data

The Gold layer provides datasets optimized for dashboard consumption.

| Dataset | Purpose |
|---------|---------|
| `machine_kpis` | Manufacturing and machine statistics |
| `quality_kpis` | Quality performance indicators |
| `traceability_fact` | Combined manufacturing and inspection records |
| `spc_metrics` | Statistical process control metrics |

The Gold layer separates analytical consumption from the underlying raw data sources.

---

## 8. Apache Airflow Orchestration

Apache Airflow coordinates the ETL workflow.

The project uses a Directed Acyclic Graph (DAG) to define the execution sequence and dependencies between processing steps.

The workflow includes:

1. Manufacturing data extraction
2. Inspection data ingestion
3. Bronze data creation
4. Silver data validation
5. Traceability data preparation
6. Gold dataset generation
7. KPI and statistical metric calculations

Airflow provides:

- Automated workflow execution
- Task dependency management
- Retry mechanisms
- Execution monitoring
- Task logs
- Failure investigation

The Airflow DAG is located at:

`airflow/dags/manufacturing_traceability_pipeline.py`

---

## 9. Streamlit Dashboard

The Streamlit application provides five analytical views.

### 9.1 Production Overview

Provides an overview of manufacturing activity.

Includes:

- Production volume
- Machine statistics
- Product type distribution
- Tool wear information
- Production trends

### 9.2 Quality Overview

Provides information about dimensional inspection performance.

Includes:

- Inspected components
- PASS/FAIL statistics
- Quality trends
- Dimensional deviations
- Quality KPIs

### 9.3 Traceability Search

The central feature of the platform.

Users can search for products using a complete or partial Product ID.

The search:

1. Finds matching Product IDs
2. Displays the available matches
3. Automatically selects the first match
4. Allows selection of another matching product
5. Displays the available manufacturing and inspection details

Example Product IDs:

- `L56162`
- `M19210`

Products without inspection results remain searchable.

### 9.4 Root Cause Analysis

Supports exploratory analysis of relationships between manufacturing conditions and quality characteristics.

Examples include:

- Tool Wear vs. Inner Diameter
- Tool Wear vs. Outer Diameter
- Rotational Speed vs. dimensional measurements
- Machine-specific quality patterns

These visualizations support investigation but do not establish causality.

### 9.5 SPC Dashboard

Provides statistical quality analysis.

Includes:

- Control charts
- Measurement distributions
- Process capability metrics
- Cp and Cpk
- Pp and Ppk

The dashboard supports the investigation of process variation and potential quality trends.

---

## 10. Project Structure

The repository is organized into separate components:

| Directory | Purpose |
|-----------|---------|
| `manufacturing_sim/` | Manufacturing event simulation |
| `cmm_sim/` | CMM inspection simulation |
| `bootstrap/` | Initial simulation data generation |
| `airflow/` | Workflow orchestration |
| `etl/` | Data ingestion and Spark transformations |
| `dashboard/` | Streamlit application |
| `shared/` | Shared configuration and utility functions |
| `sql/` | Database initialization |
| `compose.yaml` | Main Docker Compose configuration |

The ETL directory contains separate extraction and transformation scripts.

The dashboard directory contains the Streamlit pages, reusable components, and data-loading services.

---

## 11. Getting Started

### Prerequisites

- Git
- Docker Desktop or Docker Engine
- Docker Compose

The application is designed to run as a multi-container environment.

### Step 1: Clone the Repository

```bash
git clone https://github.com/HHHFlo/manufacturing-traceability-platform.git
cd manufacturing-traceability-platform
```

### Step 2: Prepare the Data Source

Download the AI4I 2020 Predictive Maintenance Dataset from the UCI Machine Learning Repository.

The source dataset is not included in this repository.

Place it in the location expected by the dataset loader.

Check `shared/ai4i_loader.py` for the configured path.

### Step 3: Start the Platform

From the project root:

```bash
docker compose up --build -d
```

Docker Compose builds and starts the configured services.

### Step 4: Check Container Status

```bash
docker compose ps
```

### Step 5: View Logs

```bash
docker compose logs -f
```

### Step 6: Open the Applications

Open the Streamlit dashboard and Apache Airflow interface using the ports configured in `compose.yaml`.

The exact service URLs depend on the local Docker Compose configuration.

### Step 7: Stop the Platform

```bash
docker compose down
```

**Note:** This is a local proof-of-concept environment. Dataset paths, environment variables, and available resources must be configured according to the Docker Compose setup.

---

## 12. Design Decisions

### Separate Manufacturing and Inspection Sources

Production and inspection data intentionally originate from different systems.

This reflects the integration challenges found in real manufacturing environments.

### PostgreSQL for Manufacturing Events

Manufacturing events are stored in a relational database to simulate a structured production system.

### JSON for CMM Inspection Results

Inspection results are generated as structured JSON files.

This represents a file-based inspection data source that must be ingested separately.

### Medallion Architecture

Bronze, Silver, and Gold layers separate:

- Raw ingestion
- Data validation
- Business transformations
- Analytical consumption

### Apache Spark

PySpark performs the transformations and 