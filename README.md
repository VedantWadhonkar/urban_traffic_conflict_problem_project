# Urban Traffic Intelligence and Risk Prediction System

## Project Overview

A final-year Computer Engineering major project designed to monitor, analyse and predict urban traffic conditions in Pune and Pimpri-Chinchwad, Maharashtra.

The system integrates real-time traffic and weather APIs, automated data collection and database management. It aims to provide historical traffic analysis, machine learning-based congestion forecasting, traffic disruption risk assessment and interactive geospatial visualization.

## Project Objectives

- Monitor real-time traffic and weather conditions.
- Develop an automated data collection pipeline.
- Build a structured historical traffic database.
- Analyse historical congestion patterns.
- Identify recurring traffic hotspots and peak traffic hours.
- Forecast future traffic congestion using machine learning.
- Assess traffic disruption risks.
- Provide actionable insights through an interactive dashboard.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend | Flask |
| Database | MySQL |
| API Quota Management | SQLite |
| Data Processing | Pandas, NumPy |
| Traffic Data | TomTom Traffic API |
| Weather Data | Open-Meteo API |
| Automation | APScheduler |
| Testing | Pytest |
| Frontend | HTML, CSS, JavaScript |
| Data Visualization | Matplotlib, Seaborn, Power BI (Planned) |
| Geospatial Visualization | Leaflet (Planned) |
| Machine Learning | Scikit-learn (Planned) |
| Cloud Deployment | AWS EC2 (Planned) |
| Version Control | Git, GitHub |

## Team Members

| Member | Responsibility |
|---|---|
| Vedant Wadhonkar | Data Analytics, Database, Backend and Initial System Development |
| Anand | Data Collection, Data Cleaning and Exploratory Data Analysis |
| Brijesh | Machine Learning and Prediction |
| Dhiraj | Frontend Development and Visualization |

## System Architecture

```text
TomTom Traffic API          Open-Meteo Weather API
         |                            |
         +-------------+--------------+
                       |
              Automated Scheduler
                       |
              API Quota Protection
                       |
            Retry and Error Handling
                       |
               Raw JSON Storage
                       |
              Data Transformation
                       |
                MySQL Database
                       |
         +-------------+--------------+
         |             |              |
    Data Analytics  ML Models   Risk Assessment
         |             |              |
         +-------------+--------------+
                       |
                 Flask Backend
                       |
           Interactive Web Dashboard
```

Analytics, machine learning, risk assessment and dashboard modules are planned for subsequent development.

## Monitoring Locations

The system is configured to monitor 20 selected locations across Pune and Pimpri-Chinchwad.

| ID | Location |
|---:|---|
| 1 | Shivajinagar |
| 2 | Hinjawadi Phase 1 |
| 3 | Hinjawadi Phase 2 |
| 4 | Wakad |
| 5 | Baner |
| 6 | Balewadi |
| 7 | Aundh |
| 8 | Kharadi |
| 9 | Viman Nagar |
| 10 | Hadapsar |
| 11 | Magarpatta |
| 12 | Swargate |
| 13 | Katraj |
| 14 | Deccan Gymkhana |
| 15 | Pune Railway Station |
| 16 | Yerawada |
| 17 | Chandani Chowk |
| 18 | Warje |
| 19 | Pimpri |
| 20 | Bhosari |

All 20 monitoring locations have successfully returned traffic flow API responses. Detailed road segment and direction verification remains pending.

## Data Collection

### Traffic Flow Data

- Current vehicle speed
- Free-flow speed
- Current travel time
- Free-flow travel time
- Road classification
- Traffic confidence score
- Road closure status
- Congestion percentage
- Delay duration
- Congestion level

### Traffic Incident Data

- Incident identification
- Incident category
- Incident description
- Magnitude of delay
- Incident start and end time
- Affected road information
- Incident length
- Delay duration
- Geographic coordinates

### Weather Data

- Temperature
- Relative humidity
- Precipitation
- Rainfall
- Weather condition
- Cloud cover
- Wind speed
- Wind gusts
- Surface pressure
- Visibility

## Automated Collection Schedule

| Data Source | Frequency | Estimated Daily Requests |
|---|---|---:|
| Traffic Flow | Every 60 minutes | 480 |
| Traffic Incidents | Every 30 minutes | 48 |
| Weather | Every 15 minutes | 96 |
| **Total** | | **624** |

Traffic flow is collected for 20 monitoring locations, traffic incidents are collected for the configured regional bounding box, and weather is collected for a central Pune location.

Request estimates exclude retries.

### Planned Historical Collection

| Duration | Estimated API Requests |
|---|---:|
| 1 Day | 624 |
| 30 Days | 18,720 |
| 60 Days | 37,440 |

Continuous historical collection is subject to API licensing, request limits and hosting availability.

## API Quota Protection

The system includes persistent API request tracking using SQLite to manage configured request limits and reduce unnecessary API usage.

| API | Daily Limit | Monthly Limit |
|---|---:|---:|
| Traffic Flow | 600 | 18,000 |
| Traffic Incidents | 60 | 1,800 |
| Weather | 120 | 3,600 |

### Protection Features

- Daily and monthly request tracking
- Persistent quota counters across application restarts
- Concurrent request protection
- Quota reservation before each API attempt
- Automatic retries with exponential backoff
- HTTP 429 rate limit handling
- Retry-After header support
- Persistent API cooldowns
- Default 15-minute cooldown
- Request blocking when configured limits are reached

These limits are internal application settings and do not represent verified provider allowances. Shared provider-level quota protection remains pending.

## Database Design

The system uses MySQL for structured data storage.

**Database Name:** `urban_traffic_db`

| Table | Description |
|---|---|
| locations | Monitoring location information |
| traffic_flow | Traffic flow observations |
| traffic_incidents | Traffic incident records |
| weather_data | Weather observations |
| collection_logs | Data collection status and errors |
| traffic_predictions | Future traffic predictions |
| risk_assessments | Traffic disruption risk assessments |
| users | User account information |

The database includes primary keys, foreign keys, indexes and unique constraints to support structured and consistent data storage.

## Project Structure

```text
urban_traffic_conflict_problem_project/
│
├── api/
│   ├── traffic_flow.py
│   ├── traffic_incidents.py
│   └── weather.py
│
├── collector/
│   ├── data_collector.py
│   ├── weather_collector.py
│   ├── location_loader.py
│   ├── location_validator.py
│   ├── traffic_pipeline.py
│   ├── incident_pipeline.py
│   ├── weather_pipeline.py
│   ├── raw_storage.py
│   ├── retry_handler.py
│   ├── quota_storage.py
│   ├── quota_manager.py
│   └── scheduler.py
│
├── database/
│   ├── connection.py
│   ├── schema.sql
│   ├── seed_locations.py
│   ├── traffic_repository.py
│   ├── incident_repository.py
│   ├── weather_repository.py
│   └── log_repository.py
│
├── data/
│   ├── locations.csv
│   ├── raw/
│   ├── processed/
│   └── runtime/
│
├── preprocessing/
├── analytics/
├── ml_models/
├── risk_assessment/
├── templates/
├── static/
├── tests/
├── docs/
├── logs/
│
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/VedantWadhonkar/urban_traffic_conflict_problem_project.git

cd urban_traffic_conflict_problem_project
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Activate on Linux:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file using `.env.example` as a reference.

Configure the required settings:

- TomTom API key
- MySQL database credentials
- Monitoring city and coordinates
- Collection intervals
- API request limits
- Retry configuration

Keep live collection disabled during development:

```env
LIVE_COLLECTION_ENABLED=false
```

### 5. Configure MySQL Database

Create the `urban_traffic_db` database and configure a dedicated database user.

Execute `database/schema.sql` using a MySQL administrator account with the required permissions.

Verify database connectivity:

```bash
python -m database.connection
```

Synchronize monitoring locations:

```bash
python -m database.seed_locations
```

### 6. Initialize API Quota Storage

```bash
python -m collector.quota_storage
```

### 7. Check API Quota Usage

```bash
python -m collector.quota_manager
```

### 8. Verify Scheduler Configuration

```bash
python -m collector.scheduler
```

The scheduler will not start automated collection while live collection is disabled.

## Automated Testing

The project includes 75 passing automated tests covering individual modules, integration workflows and end-to-end data collection.

| Test Module | Tests Passed |
|---|---:|
| API Retry Integration | 15 |
| Collection Logging | 6 |
| End-to-End Integration | 3 |
| Incident Storage | 1 |
| API Quota Management | 15 |
| Raw Data Storage | 5 |
| Retry Handler | 6 |
| Scheduler Configuration | 7 |
| Scheduler Execution | 2 |
| Traffic Pipeline | 4 |
| Traffic Storage | 1 |
| Weather and Incident Pipelines | 9 |
| Weather Storage | 1 |
| **Total** | **75** |

### Latest Test Results

- Total Tests: 75
- Passed: 75
- Failed: 0
- Success Rate: 100%
- Execution Time: 7.93 seconds
- Test Date: 2 January 2027

Run the complete test suite:

```bash
python -m pytest tests/ -v -s
```

The tests use synthetic API responses, temporary quota databases and controlled database records to verify system functionality without consuming live API quotas.

## Current Development Status

### Phase 1: Project Foundation

- [x] Project architecture and folder structure
- [x] Python environment configuration
- [x] Git and GitHub repository setup
- [x] Secure API configuration

### Phase 2: API and Database Integration

- [x] TomTom Traffic Flow API integration
- [x] TomTom Traffic Incidents API integration
- [x] Open-Meteo Weather API integration
- [x] Initial traffic and weather data transformation
- [x] Monitoring location configuration
- [x] API response validation for 20 monitoring locations
- [x] MySQL database design and integration
- [x] Database storage repositories

### Phase 3: Automated Data Collection

- [x] Collection frequency configuration
- [x] Timestamped raw JSON storage
- [x] Collection logging
- [x] Traffic flow collection pipeline
- [x] Traffic incident collection pipeline
- [x] Weather collection pipeline
- [x] Automated scheduler
- [x] Error handling and retry mechanism
- [x] Persistent per-API quota protection
- [x] HTTP 429 cooldown handling
- [x] Automated integration testing
- [x] End-to-end testing
- [ ] Provider licensing and shared quota verification
- [ ] Continuous historical data collection activation

### Phase 4: Data Cleaning and Analytics

- [ ] Historical data cleaning
- [ ] Missing value and duplicate handling
- [ ] Exploratory data analysis
- [ ] Traffic and weather data integration
- [ ] Peak-hour traffic analysis
- [ ] Traffic hotspot identification
- [ ] Advanced traffic analytics
- [ ] Power BI dashboard

### Phase 5: Machine Learning and Risk Assessment

- [ ] Feature engineering
- [ ] Traffic congestion forecasting
- [ ] Machine learning model development
- [ ] Model evaluation and comparison
- [ ] Traffic disruption risk assessment
- [ ] Prediction storage and integration

### Phase 6: Website and Deployment

- [ ] Flask REST API development
- [ ] User authentication
- [ ] Interactive traffic dashboard
- [ ] Geospatial traffic visualization
- [ ] Live and predicted traffic visualization
- [ ] System integration
- [ ] Final system testing
- [ ] AWS EC2 deployment
- [ ] Final project documentation

## Expected Outcomes

- Centralized traffic and weather monitoring system.
- Structured historical traffic dataset.
- Identification of recurring congestion patterns.
- Data-driven traffic hotspot analysis.
- Machine learning-based traffic congestion forecasts.
- Traffic disruption risk assessment.
- Interactive traffic monitoring and analytics dashboard.

## Data Sources

- [TomTom Traffic API](https://developer.tomtom.com/traffic-api)
- [Open-Meteo Weather API](https://open-meteo.com/)

Historical data collection, storage, redistribution and machine learning usage are subject to applicable provider licensing terms and request limits.

## Security

- API credentials are managed through environment variables.
- Sensitive configuration files are excluded from version control.
- Database access uses a dedicated application user.
- API quota databases are excluded from GitHub.
- Raw and processed datasets are excluded from version control.
- API error logging avoids exposing sensitive credentials.
- Live collection remains disabled until activation requirements are satisfied.

## Project Status

**Under Active Development**

The automated data collection software, database integration, scheduling, retry handling and per-API quota protection have been implemented and tested locally.

All 75 automated tests are passing.

Continuous historical data collection has not yet started. Live activation is pending provider permission verification, shared API limit confirmation and continuous hosting arrangements.

**Last Updated:** 2 January 2027

## Academic Information

**Institution:** Government College of Engineering, Yavatmal

**Department:** Computer Engineering

**Degree:** Bachelor of Technology (B.Tech)

**Project Type:** Final Year Major Project

**Batch:** 2027

---

Developed as an academic project to explore data-driven urban traffic monitoring, congestion forecasting and traffic disruption risk assessment.
