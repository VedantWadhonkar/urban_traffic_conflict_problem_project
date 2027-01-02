USE urban_traffic_db;

-- 1. Monitoring Locations

CREATE TABLE IF NOT EXISTS locations (
    location_id INT PRIMARY KEY,
    location_name VARCHAR(100) NOT NULL,
    latitude DECIMAL(9,6) NOT NULL,
    longitude DECIMAL(9,6) NOT NULL,
    category VARCHAR(50),
    city VARCHAR(50) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CHECK (latitude BETWEEN -90 AND 90),
    CHECK (longitude BETWEEN -180 AND 180)
);


-- 2. Traffic Flow

CREATE TABLE IF NOT EXISTS traffic_flow (
    flow_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    location_id INT NOT NULL,
    collected_at DATETIME(6) NOT NULL,
    road_class VARCHAR(10),
    current_speed DECIMAL(8,2),
    free_flow_speed DECIMAL(8,2),
    current_travel_time INT,
    free_flow_travel_time INT,
    confidence DECIMAL(5,4),
    road_closure BOOLEAN,
    congestion_percentage DECIMAL(5,2),
    delay_seconds INT,
    congestion_level VARCHAR(20),

    FOREIGN KEY (location_id)
        REFERENCES locations(location_id),

    UNIQUE KEY uq_flow_time (
        location_id, collected_at
    ),

    INDEX idx_flow_time (collected_at),
    INDEX idx_congestion (congestion_level)
);


-- 3. Traffic Incidents

CREATE TABLE IF NOT EXISTS traffic_incidents (
    record_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    incident_id VARCHAR(255) NOT NULL,
    collected_at DATETIME(6) NOT NULL,
    city VARCHAR(50),
    incident_category INT,
    magnitude_of_delay INT,
    description TEXT,
    start_time DATETIME,
    end_time DATETIME,
    from_location VARCHAR(255),
    to_location VARCHAR(255),
    length_meters DECIMAL(12,2),
    delay_seconds INT,
    road_numbers JSON,
    geometry JSON,
    time_validity VARCHAR(30),

    UNIQUE KEY uq_incident_snapshot (
        incident_id, collected_at
    ),

    INDEX idx_incident_time (collected_at),
    INDEX idx_incident_category (incident_category)
);


-- 4. Weather Data

CREATE TABLE IF NOT EXISTS weather_data (
    weather_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    city VARCHAR(50) NOT NULL,
    collected_at DATETIME(6) NOT NULL,
    weather_time DATETIME NOT NULL,
    latitude DECIMAL(9,6) NOT NULL,
    longitude DECIMAL(9,6) NOT NULL,
    temperature DECIMAL(6,2),
    humidity DECIMAL(5,2),
    precipitation DECIMAL(8,2),
    rainfall DECIMAL(8,2),
    weather_code INT,
    weather_condition VARCHAR(50),
    cloud_cover DECIMAL(5,2),
    wind_speed DECIMAL(8,2),
    wind_gusts DECIMAL(8,2),
    surface_pressure DECIMAL(8,2),
    visibility_meters DECIMAL(12,2),
    visibility_km DECIMAL(10,2),
    visibility_time DATETIME,

    UNIQUE KEY uq_weather_snapshot (
        latitude, longitude, collected_at
    ),

    INDEX idx_weather_time (weather_time)
);


-- 5. Collection Logs

CREATE TABLE IF NOT EXISTS collection_logs (
    log_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    api_name VARCHAR(100) NOT NULL,
    location_id INT,
    collection_time DATETIME(6) NOT NULL,
    status VARCHAR(20) NOT NULL,
    records_collected INT DEFAULT 0,
    response_time_ms INT,
    error_message TEXT,

    FOREIGN KEY (location_id)
        REFERENCES locations(location_id),

    INDEX idx_log_time (collection_time),
    INDEX idx_log_status (status)
);


-- 6. Traffic Predictions

CREATE TABLE IF NOT EXISTS traffic_predictions (
    prediction_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    location_id INT NOT NULL,
    predicted_at DATETIME(6) NOT NULL,
    prediction_for DATETIME NOT NULL,
    predicted_speed DECIMAL(8,2),
    predicted_congestion DECIMAL(5,2),
    predicted_congestion_level VARCHAR(20),
    model_name VARCHAR(100),
    model_version VARCHAR(30),

    FOREIGN KEY (location_id)
        REFERENCES locations(location_id),

    INDEX idx_prediction_time (
        location_id, prediction_for
    )
);


-- 7. Risk Assessments

CREATE TABLE IF NOT EXISTS risk_assessments (
    risk_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    location_id INT NOT NULL,
    assessed_at DATETIME(6) NOT NULL,
    congestion_risk DECIMAL(5,2),
    weather_risk DECIMAL(5,2),
    incident_risk DECIMAL(5,2),
    overall_risk_score DECIMAL(5,2),
    risk_level VARCHAR(20),
    risk_factors JSON,
    recommendation TEXT,

    FOREIGN KEY (location_id)
        REFERENCES locations(location_id),

    INDEX idx_risk_time (
        location_id, assessed_at
    ),

    CHECK (overall_risk_score BETWEEN 0 AND 100)
);


-- 8. Application Users

CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'user',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME
);