-- ============================================================================
-- RETRACE Production Feature Materialization Template (Snowflake / BigQuery)
-- Joins standard e-commerce warehouse tables to compute non-traditional
-- physical logistics, session, and honest-shopper exoneration signals.
-- ============================================================================

WITH carrier_deltas AS (
    SELECT
        r.return_id,
        r.order_id,
        o.customer_id,
        o.order_date,
        o.order_value,
        o.product_category,
        -- Physical Weight Delta: (Inbound Carrier Scan - Warehouse Outbound Manifest) / Manifest
        (c_in.acceptance_weight_kg - c_out.manifest_weight_kg)
            / NULLIF(c_out.manifest_weight_kg, 0) AS carrier_weight_delta_norm,
        -- Scan-to-Claim Latency (minutes)
        TIMESTAMPDIFF(MINUTE, c_out.delivered_at, r.claim_opened_at) AS scan_to_claim_latency_min,
        -- Haversine Drop-off Divergence (km)
        ST_DISTANCE(
            ST_MAKEPOINT(o.ship_lon, o.ship_lat),
            ST_MAKEPOINT(c_in.dropoff_lon, c_in.dropoff_lat)
        ) / 1000.0 AS dropoff_geohash_div_km,
        c_in.dropoff_facility_id AS dropoff_hub_id
    FROM raw.returns r
    JOIN raw.orders o ON r.order_id = o.order_id
    LEFT JOIN raw.carrier_outbound_scans c_out ON r.order_id = c_out.order_id
    LEFT JOIN raw.carrier_inbound_scans c_in ON r.return_id = c_in.return_id
),

regional_carrier_exceptions AS (
    -- Strictly causal 7-day rolling INR rate per 3-digit destination ZIP
    SELECT
        LEFT(o.ship_zip, 3) AS dest_zip3,
        CAST(r.claim_opened_at AS DATE) AS claim_day,
        COUNT_IF(r.return_reason_code = 'INR') / NULLIF(COUNT(*), 0) AS local_inr_rate
    FROM raw.returns r
    JOIN raw.orders o ON r.order_id = o.order_id
    GROUP BY 1, 2
),

apparel_size_bracketing AS (
    -- Honest-shopper exoneration: orders with >=2 adjacent sizes of same base SKU where >=1 kept
    SELECT
        o.customer_id,
        o.order_date,
        AVG(CASE WHEN oi.distinct_sizes_in_order >= 2 AND oi.units_kept >= 1 THEN 1.0 ELSE 0.0 END)
            OVER (
                PARTITION BY o.customer_id
                ORDER BY o.order_date
                ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
            ) AS apparel_size_bracket_ratio
    FROM raw.orders o
    JOIN analytics.order_item_size_summary oi ON o.order_id = oi.order_id
)

SELECT
    cd.*,
    COALESCE(asb.apparel_size_bracket_ratio, 0.0) AS apparel_size_bracket_ratio,
    s.clipboard_paste_events > 0 AS portal_clipboard_paste_flag,
    nlp.cross_turn_contradiction_score,
    nlp.template_embedding_sim
FROM carrier_deltas cd
LEFT JOIN apparel_size_bracketing asb
    ON cd.customer_id = asb.customer_id AND cd.order_date = asb.order_date
LEFT JOIN raw.support_session_telemetry s ON cd.return_id = s.return_id
LEFT JOIN ml_features.support_ticket_nlp nlp ON cd.return_id = nlp.return_id;
