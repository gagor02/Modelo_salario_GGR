-- ================================================
-- ACT XI: Database Schema for Salary Predictor
-- ================================================

-- Create database (run this separately if needed)
-- CREATE DATABASE salary_predictor_db;

-- Connect to database
-- \c salary_predictor_db;

-- Table to store prediction history
CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    years_experience NUMERIC(5,2) NOT NULL,
    predicted_salary NUMERIC(10,2) NOT NULL,
    prediction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Table to store training data
CREATE TABLE IF NOT EXISTS salary_data (
    id SERIAL PRIMARY KEY,
    years_experience NUMERIC(5,2) NOT NULL,
    actual_salary NUMERIC(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_prediction_date ON predictions(prediction_date);
CREATE INDEX IF NOT EXISTS idx_years_experience ON predictions(years_experience);

-- Insert sample training data
INSERT INTO salary_data (years_experience, actual_salary) VALUES
(1.1, 39343.0),
(1.3, 46205.0),
(1.5, 37731.0),
(2.0, 43525.0),
(2.2, 39891.0),
(2.9, 56642.0),
(3.0, 60150.0),
(3.2, 54445.0),
(3.7, 57189.0),
(4.0, 55794.0),
(4.5, 61111.0),
(5.1, 66029.0),
(5.3, 83088.0),
(6.0, 81363.0),
(6.8, 93940.0),
(7.1, 91738.0),
(7.9, 98273.0),
(8.2, 101302.0),
(8.7, 113812.0),
(9.0, 109431.0),
(9.5, 105582.0),
(10.3, 116969.0);

-- View to get prediction statistics
CREATE OR REPLACE VIEW prediction_stats AS
SELECT 
    COUNT(*) as total_predictions,
    AVG(years_experience) as avg_years,
    AVG(predicted_salary) as avg_salary,
    MIN(predicted_salary) as min_salary,
    MAX(predicted_salary) as max_salary
FROM predictions;

COMMENT ON TABLE predictions IS 'Stores all salary predictions made by the model';
COMMENT ON TABLE salary_data IS 'Stores the training dataset';
COMMENT ON VIEW prediction_stats IS 'Aggregated statistics of predictions';