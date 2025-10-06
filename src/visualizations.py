# Visualization Module for Airbnb Analysis
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Set style for matplotlib
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class AirbnbVisualizer:
    """
    Comprehensive visualization class for Airbnb data analysis
    """
    
    def __init__(self, data_path):
        """Initialize with cleaned data"""
        self.data_path = data_path
        self.df = None
        self.figures = {}
        
    def load_data(self):
        """Load the cleaned dataset"""
        try:
            print("Loading data for visualization...")
            self.df = pd.read_csv(self.data_path)
            print(f"✓ Data loaded successfully! Shape: {self.df.shape}")
            return True
        except Exception as e:
            print(f"✗ Error loading data: {e}")
            return False
    
    def create_property_types_chart(self, save_path=None):
        """Create property types distribution chart"""
        if 'room type' not in self.df.columns:
            print("❌ 'room type' column not found!")
            return None
        
        property_counts = self.df['room type'].value_counts()
        
        # Create plotly pie chart
        fig = px.pie(
            values=property_counts.values,
            names=property_counts.index,
            title="Distribution of Property Types",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        
        fig.update_layout(
            font=dict(size=12),
            title_font_size=16,
            showlegend=True
        )
        
        fig.update_traces(
            textposition='inside', 
            textinfo='percent+label',
            hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Percentage: %{percent}<extra></extra>'
        )
        
        if save_path:
            fig.write_html(save_path)
            print(f"✅ Property types chart saved to {save_path}")
        
        self.figures['property_types'] = fig
        return fig
    
    def create_neighbourhood_listings_chart(self, save_path=None):
        """Create neighbourhood listings bar chart"""
        if 'neighbourhood group' not in self.df.columns:
            print("❌ 'neighbourhood group' column not found!")
            return None
        
        neighbourhood_counts = self.df['neighbourhood group'].value_counts()
        
        # Create plotly bar chart
        fig = px.bar(
            x=neighbourhood_counts.index,
            y=neighbourhood_counts.values,
            title="Number of Listings by Neighbourhood Group",
            labels={'x': 'Neighbourhood Group', 'y': 'Number of Listings'},
            color=neighbourhood_counts.values,
            color_continuous_scale='viridis'
        )
        
        fig.update_layout(
            font=dict(size=12),
            title_font_size=16,
            xaxis_tickangle=-45
        )
        
        fig.update_traces(
            hovertemplate='<b>%{x}</b><br>Listings: %{y:,}<extra></extra>'
        )
        
        if save_path:
            fig.write_html(save_path)
            print(f"✅ Neighbourhood listings chart saved to {save_path}")
        
        self.figures['neighbourhood_listings'] = fig
        return fig
    
    def create_price_analysis_charts(self, save_path=None):
        """Create comprehensive price analysis charts"""
        required_cols = ['neighbourhood group', 'price']
        if not all(col in self.df.columns for col in required_cols):
            print("❌ Required price columns not found!")
            return None
        
        # Remove missing prices
        df_price = self.df.dropna(subset=['price'])
        
        # Create subplot figure
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=[
                'Price Distribution',
                'Average Price by Neighbourhood',
                'Price vs Service Fee',
                'Price Box Plot by Room Type'
            ],
            specs=[[{"type": "xy"}, {"type": "xy"}],
                   [{"type": "xy"}, {"type": "xy"}]]
        )
        
        # 1. Price distribution histogram
        fig.add_trace(
            go.Histogram(x=df_price['price'], nbinsx=50, name='Price Distribution'),
            row=1, col=1
        )
        
        # 2. Average price by neighbourhood
        avg_prices = df_price.groupby('neighbourhood group')['price'].mean().sort_values(ascending=True)
        fig.add_trace(
            go.Bar(x=avg_prices.values, y=avg_prices.index, orientation='h', name='Avg Price'),
            row=1, col=2
        )
        
        # 3. Price vs Service Fee scatter (if service fee exists)
        if 'service fee' in self.df.columns:
            df_price_service = self.df.dropna(subset=['price', 'service fee'])
            fig.add_trace(
                go.Scatter(
                    x=df_price_service['price'], 
                    y=df_price_service['service fee'],
                    mode='markers',
                    name='Price vs Service Fee',
                    opacity=0.6
                ),
                row=2, col=1
            )
        
        # 4. Price box plot by room type (if room type exists)
        if 'room type' in self.df.columns:
            room_types = df_price['room type'].unique()
            for i, room_type in enumerate(room_types):
                data = df_price[df_price['room type'] == room_type]['price']
                fig.add_trace(
                    go.Box(y=data, name=room_type, showlegend=False),
                    row=2, col=2
                )
        
        fig.update_layout(
            title_text="Comprehensive Price Analysis",
            title_font_size=16,
            height=800,
            showlegend=True
        )
        
        if save_path:
            fig.write_html(save_path)
            print(f"✅ Price analysis charts saved to {save_path}")
        
        self.figures['price_analysis'] = fig
        return fig
    
    def create_host_analysis_chart(self, save_path=None):
        """Create host performance analysis chart"""
        required_cols = ['calculated host listings count', 'availability 365']
        if not all(col in self.df.columns for col in required_cols):
            print("❌ Required host analysis columns not found!")
            return None
        
        # Remove missing values
        df_host = self.df.dropna(subset=required_cols)
        
        if len(df_host) < 10:
            print("❌ Insufficient data for host analysis!")
            return None
        
        # Create host categories
        df_host['host_category'] = pd.cut(
            df_host['calculated host listings count'], 
            bins=[0, 1, 5, 10, 50, float('inf')],
            labels=['Single', '2-5 listings', '6-10 listings', '11-50 listings', '50+ listings']
        )
        
        # Create box plot
        fig = px.box(
            df_host, 
            x='host_category', 
            y='availability 365',
            title="Availability Distribution by Host Category",
            labels={
                'host_category': 'Host Category',
                'availability 365': 'Availability (Days per Year)'
            }
        )
        
        fig.update_layout(
            font=dict(size=12),
            title_font_size=16,
            xaxis_tickangle=-45
        )
        
        if save_path:
            fig.write_html(save_path)
            print(f"✅ Host analysis chart saved to {save_path}")
        
        self.figures['host_analysis'] = fig
        return fig
    
    def create_review_analysis_heatmap(self, save_path=None):
        """Create review analysis heatmap"""
        required_cols = ['neighbourhood group', 'room type', 'review rate number']
        if not all(col in self.df.columns for col in required_cols):
            print("❌ Required review analysis columns not found!")
            return None
        
        # Remove missing values
        df_review = self.df.dropna(subset=required_cols)
        
        # Create pivot table
        review_pivot = df_review.groupby(['neighbourhood group', 'room type'])['review rate number'].mean().unstack()
        
        # Create heatmap
        fig = px.imshow(
            review_pivot.values,
            x=review_pivot.columns,
            y=review_pivot.index,
            title="Average Review Ratings: Neighbourhood vs Room Type",
            labels={'color': 'Average Rating'},
            aspect="auto"
        )
        
        fig.update_layout(
            font=dict(size=12),
            title_font_size=16
        )
        
        if save_path:
            fig.write_html(save_path)
            print(f"✅ Review heatmap saved to {save_path}")
        
        self.figures['review_heatmap'] = fig
        return fig
    
    def create_correlation_matrix(self, save_path=None):
        """Create correlation matrix for numeric variables"""
        # Select numeric columns
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) < 2:
            print("❌ Insufficient numeric columns for correlation analysis!")
            return None
        
        # Calculate correlation matrix
        corr_matrix = self.df[numeric_cols].corr()
        
        # Create heatmap
        fig = px.imshow(
            corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.index,
            title="Correlation Matrix of Numeric Variables",
            labels={'color': 'Correlation Coefficient'},
            aspect="auto",
            color_continuous_scale='RdBu',
            zmin=-1,
            zmax=1
        )
        
        fig.update_layout(
            font=dict(size=10),
            title_font_size=16,
            width=800,
            height=600
        )
        
        if save_path:
            fig.write_html(save_path)
            print(f"✅ Correlation matrix saved to {save_path}")
        
        self.figures['correlation_matrix'] = fig
        return fig
    
    def create_geographic_distribution(self, save_path=None):
        """Create geographic distribution map"""
        required_cols = ['lat', 'long', 'neighbourhood group', 'price']
        if not all(col in self.df.columns for col in required_cols):
            print("❌ Required geographic columns not found!")
            return None
        
        # Remove missing coordinates
        df_geo = self.df.dropna(subset=['lat', 'long'])
        
        if len(df_geo) < 10:
            print("❌ Insufficient geographic data!")
            return None
        
        # Sample data for performance (if dataset is large)
        if len(df_geo) > 10000:
            df_geo = df_geo.sample(10000, random_state=42)
            print(f"📊 Sampling {len(df_geo)} points for map visualization")
        
        # Create scatter map
        fig = px.scatter_mapbox(
            df_geo,
            lat="lat",
            lon="long",
            color="neighbourhood group",
            size="price",
            hover_data=["price", "neighbourhood group"],
            title="Geographic Distribution of Airbnb Listings",
            mapbox_style="open-street-map",
            height=600
        )
        
        fig.update_layout(
            font=dict(size=12),
            title_font_size=16,
            margin={"r":0,"t":30,"l":0,"b":0}
        )
        
        if save_path:
            fig.write_html(save_path)
            print(f"✅ Geographic distribution map saved to {save_path}")
        
        self.figures['geographic_distribution'] = fig
        return fig
    
    def create_comprehensive_dashboard(self, save_path=None):
        """Create a comprehensive dashboard with multiple charts"""
        print("🎨 Creating comprehensive dashboard...")
        
        # Load data if not already loaded
        if self.df is None:
            if not self.load_data():
                return None
        
        # Create all individual charts
        charts_created = []
        
        try:
            if self.create_property_types_chart():
                charts_created.append("Property Types")
        except Exception as e:
            print(f"⚠️ Property types chart failed: {e}")
        
        try:
            if self.create_neighbourhood_listings_chart():
                charts_created.append("Neighbourhood Listings")
        except Exception as e:
            print(f"⚠️ Neighbourhood chart failed: {e}")
        
        try:
            if self.create_price_analysis_charts():
                charts_created.append("Price Analysis")
        except Exception as e:
            print(f"⚠️ Price analysis failed: {e}")
        
        try:
            if self.create_host_analysis_chart():
                charts_created.append("Host Analysis")
        except Exception as e:
            print(f"⚠️ Host analysis failed: {e}")
        
        try:
            if self.create_review_analysis_heatmap():
                charts_created.append("Review Heatmap")
        except Exception as e:
            print(f"⚠️ Review heatmap failed: {e}")
        
        try:
            if self.create_correlation_matrix():
                charts_created.append("Correlation Matrix")
        except Exception as e:
            print(f"⚠️ Correlation matrix failed: {e}")
        
        print(f"✅ Dashboard created with {len(charts_created)} charts: {', '.join(charts_created)}")
        
        # Create summary HTML if save_path provided
        if save_path and self.figures:
            self._create_dashboard_html(save_path, charts_created)
        
        return self.figures
    
    def _create_dashboard_html(self, save_path, charts_created):
        """Create HTML dashboard file"""
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Airbnb Data Analysis Dashboard</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .chart-container {{ margin-bottom: 40px; }}
                .summary {{ background-color: #f5f5f5; padding: 20px; margin-bottom: 30px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🏠 Airbnb Data Analysis Dashboard</h1>
                <p>Comprehensive analysis of {len(self.df):,} Airbnb listings</p>
            </div>
            
            <div class="summary">
                <h2>📊 Analysis Summary</h2>
                <ul>
                    <li>Total Records Analyzed: {len(self.df):,}</li>
                    <li>Charts Generated: {len(charts_created)}</li>
                    <li>Charts Created: {', '.join(charts_created)}</li>
                </ul>
            </div>
            
            <div class="chart-container">
                <p>Individual chart files have been generated. Open each .html file to view the interactive charts.</p>
            </div>
        </body>
        </html>
        """
        
        try:
            with open(save_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print(f"✅ Dashboard HTML saved to {save_path}")
        except Exception as e:
            print(f"❌ Error creating dashboard HTML: {e}")
    
    def save_all_charts(self, output_dir="visualizations"):
        """Save all generated charts to specified directory"""
        import os
        
        # Create directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        saved_count = 0
        for chart_name, fig in self.figures.items():
            try:
                file_path = os.path.join(output_dir, f"{chart_name}.html")
                fig.write_html(file_path)
                saved_count += 1
                print(f"✅ Saved {chart_name} to {file_path}")
            except Exception as e:
                print(f"❌ Error saving {chart_name}: {e}")
        
        print(f"\n📊 Saved {saved_count} charts to {output_dir}/ directory")
        return saved_count

# Example usage
if __name__ == "__main__":
    print("Airbnb Visualization Module")
    print("="*40)
    print("This module creates comprehensive visualizations for Airbnb data.")
    print("\nUsage:")
    print("1. viz = AirbnbVisualizer('data/processed/cleaned_data.csv')")
    print("2. viz.load_data()")
    print("3. viz.create_comprehensive_dashboard()")
    print("4. viz.save_all_charts('static/charts')")