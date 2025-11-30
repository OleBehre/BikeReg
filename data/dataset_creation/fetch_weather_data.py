# -*- coding: utf-8 -*-
# ---
# jupyter:
#   jupytext:
#     cell_metadata_filter: -all
#     custom_cell_magics: kql
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.11.2
# ---

# %%
import datetime as dt
from wetterdienst.provider.dwd.observation import DwdObservationRequest
import pandas as pd
import numpy as np
import time
from functools import reduce # For merging multiple dataframes
from pytz import timezone


# %%
# Configuration
start_year = 2016
end_year = 2026 # Fetching 10 full years (2016-2025). Be prepared for long runtime and large file.
mannheim_coords = (49.487, 8.466)
distance_km = 20
output_filename = "mannheim_hourly_weather_2016_2026_2.csv"
berlin_tz = timezone("Europe/Berlin")


# %%
# List of hourly datasets to fetch for your specified categories
# Each corresponds to a group of parameters available hourly.
hourly_datasets_to_fetch = [
    "precipitation",    # Downfall: precipitation_height, precipitation_form
    "temperature_air",  # Temperature: temperature_air_mean_2m, humidity, temperature_dew_point_mean_2m
    "solar",            # Radiation: sunshine_duration, global_radiation, diffuse_radiation, long_wave_radiation
]

# %%
all_merged_dfs = {} # To store the final, merged DataFrame for each year

# %%
print(f"Starting hourly data fetch for Downfall, Temperature, and Radiation from {start_year} to {end_year-1}...")

# %%
for year in range(start_year, end_year):
    print(f"\n--- Processing year: {year} ---")
    dfs_for_year = [] # To store individual dataset DFs for the current year

    for dataset_name in hourly_datasets_to_fetch:
        print(f"  Fetching '{dataset_name}' for {year}...")
        try:
            current_start_date = dt.datetime(year, 1, 1)
            current_end_date = dt.datetime(year, 12, 31)

            request = DwdObservationRequest(
                parameters=("hourly", dataset_name),
                start_date=current_start_date,
                end_date=current_end_date
            )

            stations = request.filter_by_distance(
                latlon=mannheim_coords,
                distance=distance_km
            )

            values = stations.values.all()
            polars_df = values.df

            df_dataset = polars_df.to_pandas()

            # Handle timezone issue
            if "date" in df_dataset.columns:
                try:
                    import pytz
                    berlin_tz = pytz.timezone("Europe/Berlin")

                    # Ensure it's timezone-aware before converting
                    if df_dataset["date"].dt.tz is None:
                        df_dataset["date"] = df_dataset["date"].dt.tz_localize("UTC")

                    # Convert UTC → Berlin time and remove tz info if desired
                    df_dataset["date"] = df_dataset["date"].dt.tz_convert(berlin_tz)

                except Exception as e:
                    print(f"⚠️ Timezone conversion failed: {e}")

            if not df_dataset.empty:
                # Pivot to wide format immediately for merging
                df_wide_dataset = df_dataset.pivot_table(
                    index=['station_id', 'date'], # Only station_id and date for merging keys
                    columns='parameter',
                    values='value'
                ).reset_index()
                dfs_for_year.append(df_wide_dataset)
                print(f"    Fetched {len(df_wide_dataset)} rows for '{dataset_name}'.")
            else:
                print(f"    No data found for '{dataset_name}' for year {year}.")

        except Exception as e:
            print(f"    Error fetching '{dataset_name}' for year {year}: {e}")

        time.sleep(0.5) # Be polite to the DWD server

    # After fetching all datasets for the current year, merge them
    if dfs_for_year:
        print(f"  Merging {len(dfs_for_year)} datasets for year {year}...")
        # Use reduce to merge all dataframes in the list
        df_year_merged = reduce(lambda left, right: pd.merge(left, right, on=['station_id', 'date'], how='outer'), dfs_for_year)
        all_merged_dfs[year] = df_year_merged
        print(f"  Successfully merged data for year {year}. Total columns: {len(df_year_merged.columns)}")
    else:
        print(f"  No data to merge for year {year}.")

# %%
# --- After processing all years and datasets ---
if all_merged_dfs:
    print("\n--- Concatenating all years ---")
    # Concatenate all yearly merged DataFrames into a single one
    final_combined_df = pd.concat(all_merged_dfs.values(), ignore_index=True)

    print(f"\nTotal rows in final combined DataFrame: {len(final_combined_df)}")
    print("Final Combined DataFrame Head:")
    print(final_combined_df.head())
    print(f"\nAll unique parameters (columns) in the final DataFrame: {final_combined_df.columns.tolist()}")


    # Save the combined DataFrame to Excel
    try:
        final_combined_df.to_csv(output_filename, index=False)
        print(f"\nSuccessfully saved all combined data to '{output_filename}'")
    except ImportError:
        print("\nError: 'openpyxl' library not found. Please install it using: pip install openpyxl")
    except Exception as e:
        print(f"\nAn error occurred while saving to Excel: {e}")
else:
    print("\nNo data was successfully fetched and merged for any year.")
