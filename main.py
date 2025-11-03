import pandas as pd
import os
from typing import Tuple, Optional

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, 'data')

FB_FILE_PATH = os.path.join(DATA_DIR, 'facebook_ads.csv')
SHOPIFY_FILE_PATH = os.path.join(DATA_DIR, 'shopify_sales.csv')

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

if __name__ == "__main__":
    print("ETL-pipeline is launched")
    
    data = extract()
    
    if data:
        df_fb, df_shopify = data
        print("\n--- (E) EXTRACT: Completed Successfully ---")
        
        # Here will call (T и L)
        # transform(df_fb, df_shopify) 
        
    else:
        print("\n--- (E) EXTRACT: Step failed. Pipeline stopped ---")
