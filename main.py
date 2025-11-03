import pandas as pd
import os
from typing import Tuple, Optional, List
from sqlalchemy import create_engine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, 'data')

FB_FILE_PATH = os.path.join(DATA_DIR, 'facebook_ads.csv')
SHOPIFY_FILE_PATH = os.path.join(DATA_DIR, 'shopify_sales.csv')

DB_PATH = os.path.join(BASE_DIR, 'marketing_data.db')

# --- 1: EXTRACT ---

def extract() -> Optional[Tuple[pd.DataFrame, pd.DataFrame]]:
    
    print("--- (E) EXTRACT: Start ---")
    
    try:
        df_fb = pd.read_csv(FB_FILE_PATH)
        print(f"Successfully Upload: {FB_FILE_PATH}")
        
        df_shopify = pd.read_csv(SHOPIFY_FILE_PATH)
        print(f"Successfully Upload: {SHOPIFY_FILE_PATH}")

        print("\n[INFO] Facebook Ads Data:")
        df_fb.info()
        
        print("\n[INFO] Shopify Sales Data:")
        df_shopify.info()

        print("--- (E) EXTRACT: Completed ---")
        
        return df_fb, df_shopify

    except FileNotFoundError as e:
        print(f"[Error] File not found: {e}")
        return None
    except Exception as e:
        print(f"[Error] Failed to read files: {e}")
        return None
    

def transform(df_fb: pd.DataFrame, df_shopify: pd.DataFrame) -> Optional[pd.DataFrame]:
    
    print("\n--- (T) TRANSFORM: Start ---")
    
    print("TRANSFORM Shopify...")
    
    # "problem: `created_at` (object) -> datetime
    df_shopify['created_at'] = pd.to_datetime(df_shopify['created_at'], errors='coerce')

    # "without `utm_campaign`
    df_shopify = df_shopify.dropna(subset=['utm_campaign'])
    
    # business. Only "completed".
    df_shopify_clean = df_shopify.query("status == 'completed' and utm_source == 'facebook'").copy()

    # create column-date for JOIN with Facebook
    df_shopify_clean['date'] = df_shopify_clean['created_at'].dt.date
    
    # aggregation Shopify: group by `date` & `utm_campaign`
    df_shopify_agg = df_shopify_clean.groupby(['date', 'utm_campaign']).agg(
        total_revenue=('total_price', 'sum'),
        total_orders=('order_id', 'count')
    ).reset_index()

    print("Shopify's data is aggregated!")
    
    
    print("TRANSFORM Facebook...")
    
    # "Problem 1: `date` (object) -> datetime
    df_fb['date'] = pd.to_datetime(df_fb['date'], errors='coerce')
    df_fb['date'] = df_fb['date'].dt.date
    
    # Agg Facebook: Group by `date` & `campaign_name`
    df_fb_agg = df_fb.groupby(['date', 'campaign_name']).agg(
        total_spend=('spend', 'sum'),
        total_clicks=('clicks', 'sum'),
        total_impressions=('impressions', 'sum')
    ).reset_index()
    
    print("Facebook's data is aggregated!")

    # --- JOIN  ---
    print("Join......")
    
    # `campaign_name` (FB) & `utm_campaign` (Shopify) JOIN
    df_final = pd.merge(
        df_fb_agg,
        df_shopify_agg,
        left_on=['date', 'campaign_name'],
        right_on=['date', 'utm_campaign'],
        how='left' # 'left' JOIN - for all company from FB
    )
    
    # --- (Post-Processing) ---
    
    # Drop column `utm_campaign` from df_shopify_agg
    df_final = df_final.drop(columns=['utm_campaign'])
    
    # After  'left' JOIN company without sales ->  `NaN` (Not a Number)
    # Replace with 0.
    fill_values = {
        'total_revenue': 0,
        'total_orders': 0
    }
    df_final = df_final.fillna(value=fill_values)
    
    # float to int
    df_final['total_orders'] = df_final['total_orders'].astype(int)
    
    print("--- (T) TRANSFORM: Completed ---")
    
    print("\n[INFO] Final Data Mart(first 5 rows):")
    print(df_final.head())
    print("\n[INFO] Final Matr's schema: ")
    df_final.info()
    
    return df_final


def load(df: pd.DataFrame, db_path: str, table_name: str):
    
    print("\n--- (L) LOAD: Start ---")
    
    try:
        # (connection string)
        engine = create_engine(f'sqlite:///{db_path}')
        
        #Final Magic!
        df.to_sql(
            table_name,             
            con=engine,             
            if_exists='replace',    
            index=False            
        )
        
        print(f"Data successfully loaded into '{table_name}' in  '{db_path}'")
        print("--- (L) LOAD: Completed ---")
        
    except Exception as e:
        print(f"[Error] failed to load data in SQLite: {e}")




if __name__ == "__main__":
    print("ETL-pipeline is launched")
    
    data = extract()
    
    if data:
        df_fb, df_shopify = data
        print("\n--- (E) EXTRACT: Completed Successfully ---")
        
        df_final = transform(df_fb, df_shopify)
        
        if df_final is not None:
            print("\n--- (T) TRANSFORM: Completed Successfully ---")
            load(df_final, DB_PATH, table_name="marketing_performance")
            
        else:
            print("\n--- (T) TRANSFORM: Step failed. Pipeline stopped ---")
        
    else:
        print("\n--- (E) EXTRACT: Step failed. Pipeline stopped ---")
