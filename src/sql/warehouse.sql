create table dim_zone (zone_id text primary key);
create table dim_crop (zone_id text primary key, crop text, area_m2 float, kc float, moisture_min float, moisture_max float, deficit_threshold_mm float);
create table dim_device (device_id text primary key, device_type text, zone_id text);
create table dim_time (time_id timestamp primary key, date date, hour int);
create table fact_zone_hourly (time_id timestamp references dim_time, zone_id text references dim_zone,
  device_id text references dim_device, param text, avg_value float, samples int, out_of_range int,
  primary key (time_id, device_id, param));
create table fact_irrigation (date date, zone_id text references dim_zone, tmin float, tmax float,
  et0_mm float, rain_mm float, irrigation_l float, deficit_prev_mm float, deficit_mm float, primary key (date, zone_id));
create table fact_recommendation (date date, zone_id text references dim_zone, status text, volume_l float,
  deficit_mm float, reason text, primary key (date, zone_id));
create table dq_report (day text, kind text, injected int, caught int, primary key (day, kind));
create table rt_agg (window_min int, window_start timestamptz, zone_id text, param text, avg_value float,
  primary key (window_min, window_start, zone_id, param));
create table rt_alert (bucket timestamptz, device_id text, param text, zone_id text, ts timestamptz, value float,
  primary key (bucket, device_id, param));
