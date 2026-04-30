select *
from global_weather__climate_data_by_pelmorex_weather_source.pws_bi_sample.point_climatology_day
limit 100;

select *
from global_weather__climate_data_by_pelmorex_weather_source.pws_bi_sample.point_history_day
limit 100;

select 
distinct(city_name ||','||country_code) as cities
from global_weather__climate_data_by_pelmorex_weather_source.pws_bi_sample.point_history_day
order by 1;
 
select
min(date_valid_std) as min_date,
max(date_valid_std) as max_date
from global_weather__climate_data_by_pelmorex_weather_source.pws_bi_sample.point_history_day;

select *
from DEMO_DB.UNQUE.DIM_PRODUCTS
limit 100;