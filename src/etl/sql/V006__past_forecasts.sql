-- =============================================================================
-- V006 - Past forecasts shown against reality on the market sheet.
-- For the 12 most recent months, what the champion would have forecast h months earlier:
-- the model is trained only up to the oldest origin shown (trained_until_calendar_id), so
-- each forecast uses nothing but prices that existed at its origin.
-- Display only: never used to choose models, calibrate intervals or compute test scores.
-- =============================================================================

CREATE TABLE fact_past_forecast (
    run_id                     INTEGER        NOT NULL REFERENCES training_run (run_id),
    series_id                  INTEGER        NOT NULL REFERENCES dim_series_catalog (series_id),
    horizon_months             SMALLINT       NOT NULL CHECK (horizon_months IN (1, 3, 6)),
    target_calendar_id         INTEGER        NOT NULL REFERENCES dim_calendar (calendar_id),
    origin_calendar_id         INTEGER        NOT NULL REFERENCES dim_calendar (calendar_id),
    trained_until_calendar_id  INTEGER        NOT NULL REFERENCES dim_calendar (calendar_id),
    yhat_point                 NUMERIC(14, 4) NOT NULL CHECK (yhat_point > 0),
    -- NULL when the calibration window has no residual for the group.
    yhat_lower_80              NUMERIC(14, 4),
    yhat_upper_80              NUMERIC(14, 4),
    model_name                 VARCHAR(50)    NOT NULL,
    PRIMARY KEY (run_id, series_id, horizon_months, target_calendar_id),
    CONSTRAINT chk_past_forecast_interval CHECK (yhat_lower_80 <= yhat_upper_80),
    CONSTRAINT chk_past_forecast_order
        CHECK (origin_calendar_id < target_calendar_id
               AND trained_until_calendar_id <= origin_calendar_id)
);
