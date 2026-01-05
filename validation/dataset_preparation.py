"""
Dataset Preparation for Paper Validation

This script prepares a public dataset (UCI ML or Kaggle) for validation
of the multi-site allocation algorithm described in the paper.

Adapts external dataset to match the format expected by the allocation system:
- Multiple products
- Multiple sites (JAG/MAN)
- Multiple customers (Key Accounts)
- Weekly demand
- Production capacity
- WOI parameters
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class DatasetPreparator:
    """Prepares public datasets for allocation algorithm validation"""

    def __init__(self, source_path: str, output_dir: str = "prepared_data"):
        self.source_path = Path(source_path)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def load_kaggle_m5(self):
        """
        Load M5 Forecasting dataset from Kaggle
        https://www.kaggle.com/c/m5-forecasting-accuracy

        Returns:
            DataFrame with sales data
        """
        logger.info("Loading Kaggle M5 dataset...")

        # Load calendar
        calendar = pd.read_csv(self.source_path / "calendar.csv")

        # Load sales
        sales = pd.read_csv(self.source_path / "sales_train_validation.csv")

        # Load prices (optional)
        try:
            prices = pd.read_csv(self.source_path / "sell_prices.csv")
        except FileNotFoundError:
            prices = None

        return sales, calendar, prices

    def transform_to_allocation_format(self, sales_df: pd.DataFrame, calendar_df: pd.DataFrame):
        """
        Transform M5 format to allocation system format

        Args:
            sales_df: M5 sales data
            calendar_df: M5 calendar data

        Returns:
            DataFrame in allocation system format
        """
        logger.info("Transforming dataset to allocation format...")

        # Sample subset of products (10 products for faster validation)
        sample_products = sales_df['item_id'].unique()[:10]
        sales_subset = sales_df[sales_df['item_id'].isin(sample_products)].copy()

        # Melt sales data from wide to long format
        value_cols = [col for col in sales_subset.columns if col.startswith('d_')]
        id_cols = ['item_id', 'dept_id', 'cat_id', 'store_id', 'state_id']

        sales_long = sales_subset.melt(
            id_vars=id_cols,
            value_vars=value_cols,
            var_name='day',
            value_name='sales'
        )

        # Merge with calendar to get dates
        sales_long['d'] = sales_long['day'].str.extract('(\d+)').astype(int)
        sales_long = sales_long.merge(
            calendar_df[['d', 'date', 'wm_yr_wk']],
            on='d',
            how='left'
        )

        # Convert store_id to site (JAG/MAN mapping)
        # CA stores → JAG, TX stores → MAN, WI stores → JAG
        def map_store_to_site(store_id):
            if store_id.startswith('CA'):
                return 'JAG'
            elif store_id.startswith('TX'):
                return 'MAN'
            else:
                return 'JAG'

        sales_long['origin'] = sales_long['store_id'].apply(map_store_to_site)

        # Aggregate to weekly level
        sales_weekly = sales_long.groupby(
            ['item_id', 'origin', 'wm_yr_wk', 'dept_id']
        ).agg({'sales': 'sum'}).reset_index()

        # Create product identifier
        sales_weekly['product'] = sales_weekly['item_id'] + '_' + sales_weekly['dept_id']

        # Simulate Key Accounts (map departments to KAs)
        ka_mapping = {
            'HOBBIES': 'CLARO_BR',
            'HOUSEHOLD': 'TIM_BRA',
            'FOODS': 'VIVO_BRA'
        }
        sales_weekly['key_account_code'] = sales_weekly['dept_id'].map(
            lambda x: ka_mapping.get(x.split('_')[0], 'RETAIL_BRA')
        )

        # Add WOI parameters (simulated based on sales patterns)
        sales_weekly['sell_in_lifetime'] = sales_weekly.groupby('product')['sales'].transform('sum') * 0.8
        sales_weekly['activations_lifetime'] = sales_weekly.groupby('product')['sales'].transform('sum') * 0.6
        sales_weekly['avg_activations'] = sales_weekly.groupby('product')['sales'].transform('mean') * 4

        # Calculate capacity (1.2x demand for feasibility)
        weekly_demand = sales_weekly.groupby(['origin', 'wm_yr_wk'])['sales'].sum()
        capacity = (weekly_demand * 1.2).astype(int)

        # Pivot to get one_plan_week columns
        sales_pivot = sales_weekly.pivot_table(
            index=['product', 'origin', 'key_account_code'],
            columns='wm_yr_wk',
            values='sales',
            fill_value=0
        ).reset_index()

        # Rename week columns
        week_cols = [col for col in sales_pivot.columns if isinstance(col, int)]
        for i, col in enumerate(week_cols[:5], start=1):
            sales_pivot.rename(columns={col: f'one_plan_week{i}'}, inplace=True)
            sales_pivot.rename(columns={col: f'ka_orders_week{i}'}, inplace=True)

        # Add metadata columns
        sales_pivot['material_id'] = 'MAT_' + sales_pivot['product']
        sales_pivot['year_month'] = pd.Timestamp('2025-10-01')
        sales_pivot['req_qty'] = sales_pivot[[c for c in sales_pivot.columns if 'ka_orders' in c]].sum(axis=1)

        logger.info(f"Transformed dataset: {len(sales_pivot)} rows, {len(sales_pivot['product'].unique())} products")

        return sales_pivot, capacity

    def save_prepared_dataset(self, df: pd.DataFrame, filename: str = "validation_dataset.csv"):
        """Save prepared dataset to output directory"""
        output_path = self.output_dir / filename
        df.to_csv(output_path, index=False)
        logger.info(f"Saved prepared dataset to {output_path}")
        return output_path

    def generate_summary_report(self, df: pd.DataFrame):
        """Generate summary statistics for prepared dataset"""
        logger.info("\n" + "="*60)
        logger.info("DATASET SUMMARY REPORT")
        logger.info("="*60)

        logger.info(f"\nTotal Records: {len(df)}")
        logger.info(f"Unique Products: {df['product'].nunique()}")
        logger.info(f"Sites: {df['origin'].unique().tolist()}")
        logger.info(f"Key Accounts: {df['key_account_code'].unique().tolist()}")

        logger.info("\nProducts by Origin:")
        origin_counts = df.groupby('origin')['product'].nunique()
        for origin, count in origin_counts.items():
            logger.info(f"  {origin}: {count} products")

        logger.info("\nProduct Classification:")
        product_origins = df.groupby('product')['origin'].nunique()
        single_origin = (product_origins == 1).sum()
        dual_origin = (product_origins == 2).sum()
        logger.info(f"  Single-Origin: {single_origin} products ({single_origin/len(product_origins)*100:.1f}%)")
        logger.info(f"  Dual-Origin: {dual_origin} products ({dual_origin/len(product_origins)*100:.1f}%)")

        demand_cols = [c for c in df.columns if 'ka_orders' in c]
        if demand_cols:
            logger.info("\nDemand Statistics:")
            total_demand = df[demand_cols].sum().sum()
            logger.info(f"  Total Demand: {total_demand:,.0f} units")
            logger.info(f"  Avg per Product: {total_demand/df['product'].nunique():,.0f} units")

        logger.info("\n" + "="*60)


def main():
    """Main execution function"""

    # Example usage with Kaggle M5 dataset
    # Download from: https://www.kaggle.com/c/m5-forecasting-accuracy/data

    source_path = "m5-forecasting-accuracy"  # Update with actual path

    preparator = DatasetPreparator(source_path)

    # Load raw data
    sales, calendar, prices = preparator.load_kaggle_m5()

    # Transform to allocation format
    allocation_df, capacity = preparator.transform_to_allocation_format(sales, calendar)

    # Save prepared dataset
    output_file = preparator.save_prepared_dataset(allocation_df)

    # Generate summary report
    preparator.generate_summary_report(allocation_df)

    logger.info("\n✅ Dataset preparation completed successfully!")
    logger.info(f"📁 Prepared dataset saved to: {output_file}")
    logger.info("\n📌 Next steps:")
    logger.info("  1. Review prepared dataset: validation/prepared_data/validation_dataset.csv")
    logger.info("  2. Run experiments: python run_experiments.py")
    logger.info("  3. Analyze results: jupyter notebook analyze_results.ipynb")


if __name__ == "__main__":
    main()
