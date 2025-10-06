# Fixed Flask App with Correct Method Calls

from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
import pandas as pd
import os
import json
from datetime import datetime
import traceback
from werkzeug.utils import secure_filename

# Import our custom modules
import sys
sys.path.append('src')

try:
    from data_cleaning import AirbnbDataCleaner
    from eda_analysis import AirbnbEDA
    from visualizations import AirbnbVisualizer
except ImportError as e:
    print(f"Warning: Could not import custom modules: {e}")
    print("Make sure all modules are in the src/ directory")

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'data/raw'
app.config['PROCESSED_FOLDER'] = 'data/processed'
app.config['CHARTS_FOLDER'] = 'static/charts'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# Allowed file extensions
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}

# Ensure directories exist
for folder in [app.config['UPLOAD_FOLDER'], app.config['PROCESSED_FOLDER'], app.config['CHARTS_FOLDER']]:
    os.makedirs(folder, exist_ok=True)

# Global variables to store analysis state
analysis_state = {
    'data_loaded': False,
    'data_cleaned': False,
    'analysis_complete': False,
    'visualizations_created': False,
    'file_path': None,
    'cleaned_file_path': None,
    'original_filename': None,
    'file_size': None,
    'results': {}
}

def allowed_file(filename):
    """Check if file has allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_file_size_mb(file_path):
    """Get file size in MB"""
    if os.path.exists(file_path):
        return round(os.path.getsize(file_path) / (1024 * 1024), 2)
    return 0

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html', state=analysis_state)

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    """Handle file upload"""
    if request.method == 'GET':
        return render_template('upload.html')
    
    try:
        print("=== FILE UPLOAD REQUEST ===")
        print(f"Request method: {request.method}")
        print(f"Request files: {list(request.files.keys())}")
        
        # Check if file is in request
        if 'file' not in request.files:
            print("❌ No 'file' key in request.files")
            return jsonify({'error': 'No file uploaded', 'details': 'File key missing from request'}), 400
        
        file = request.files['file']
        print(f"File object: {file}")
        print(f"Filename: {file.filename}")
        
        # Check if file was selected
        if file.filename == '' or file.filename is None:
            print("❌ No file selected")
            return jsonify({'error': 'No file selected', 'details': 'Please select a file'}), 400
        
        # Check file extension
        if not allowed_file(file.filename):
            print(f"❌ Invalid file extension: {file.filename}")
            return jsonify({
                'error': 'Invalid file format', 
                'details': f'Supported formats: {", ".join(ALLOWED_EXTENSIONS)}'
            }), 400
        
        # Create secure filename
        original_filename = file.filename
        secure_name = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"airbnb_data_{timestamp}_{secure_name}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        print(f"Saving file to: {file_path}")
        
        # Save the file
        try:
            file.save(file_path)
            print("✅ File saved successfully")
        except Exception as e:
            print(f"❌ Error saving file: {e}")
            return jsonify({'error': 'Failed to save file', 'details': str(e)}), 500
        
        # Verify file was saved and get size
        if not os.path.exists(file_path):
            print("❌ File was not saved properly")
            return jsonify({'error': 'File upload failed', 'details': 'File not found after upload'}), 500
        
        file_size_mb = get_file_size_mb(file_path)
        print(f"✅ File uploaded successfully. Size: {file_size_mb}MB")
        
        # Quick validation - try to read first few rows
        try:
            if file_path.endswith('.csv'):
                test_df = pd.read_csv(file_path, nrows=5)
            else:
                test_df = pd.read_excel(file_path, nrows=5)
            
            print(f"✅ File validation passed. Columns: {len(test_df.columns)}, Sample rows: {len(test_df)}")
            
        except Exception as e:
            print(f"❌ File validation failed: {e}")
            # Remove invalid file
            try:
                os.remove(file_path)
            except:
                pass
            return jsonify({
                'error': 'Invalid file format or corrupted file', 
                'details': f'Could not read file: {str(e)}'
            }), 400
        
        # Update analysis state
        analysis_state.update({
            'file_path': file_path,
            'original_filename': original_filename,
            'file_size': file_size_mb,
            'data_loaded': True,
            'data_cleaned': False,
            'analysis_complete': False,
            'visualizations_created': False,
            'cleaned_file_path': None,
            'results': {}
        })
        
        print("✅ Analysis state updated")
        print(f"State: {analysis_state}")
        
        return jsonify({
            'success': True,
            'message': f'File "{original_filename}" uploaded successfully! ({file_size_mb}MB)',
            'filename': filename,
            'size': file_size_mb,
            'original_name': original_filename
        })
        
    except Exception as e:
        print(f"❌ Unexpected error during upload: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        return jsonify({
            'error': 'Upload failed due to server error',
            'details': str(e)
        }), 500

@app.route('/api/analyze/clean', methods=['POST'])
def clean_data():
    """Clean the uploaded data"""
    if not analysis_state['data_loaded']:
        return jsonify({'error': 'No data loaded. Please upload a file first.'}), 400
    
    try:
        print("=== STARTING DATA CLEANING ===")
        print(f"File path: {analysis_state['file_path']}")
        
        # Initialize cleaner
        cleaner = AirbnbDataCleaner(analysis_state['file_path'])
        
        # Load and clean data
        if not cleaner.load_data():
            return jsonify({'error': 'Failed to load uploaded data'}), 500
        
        print("✅ Data loaded for cleaning")
        
        # Analyze data quality
        quality_report = cleaner.analyze_data_quality()
        print("✅ Data quality analysis complete")
        
        # Clean the data
        cleaned_data = cleaner.clean_data()
        
        if cleaned_data is None:
            return jsonify({'error': 'Data cleaning process failed'}), 500
        
        print("✅ Data cleaning complete")
        
        # Save cleaned data
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        cleaned_filename = f"cleaned_airbnb_data_{timestamp}.csv"
        cleaned_path = os.path.join(app.config['PROCESSED_FOLDER'], cleaned_filename)
        
        if cleaner.save_cleaned_data(cleaned_path):
            analysis_state['cleaned_file_path'] = cleaned_path
            analysis_state['data_cleaned'] = True
            
            # Get cleaning report
            cleaning_report = cleaner.get_cleaning_report()
            analysis_state['results']['cleaning_report'] = cleaning_report
            
            print("✅ Cleaned data saved successfully")
            
            return jsonify({
                'success': True,
                'message': 'Data cleaned successfully!',
                'report': {
                    'original_records': cleaning_report['original_shape'][0],
                    'cleaned_records': cleaning_report['cleaned_shape'][0],
                    'retention_rate': f"{cleaning_report['retention_rate']:.1f}%",
                    'columns_dropped': list(cleaning_report['columns_dropped'])
                }
            })
        else:
            return jsonify({'error': 'Failed to save cleaned data'}), 500
        
    except Exception as e:
        print(f"❌ Data cleaning error: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        return jsonify({'error': f'Data cleaning failed: {str(e)}'}), 500

@app.route('/api/analyze/eda', methods=['POST'])
def run_eda():
    """Run exploratory data analysis - FIXED VERSION"""
    if not analysis_state['data_cleaned']:
        return jsonify({'error': 'No cleaned data available. Please clean the data first.'}), 400
    
    try:
        print("=== STARTING EDA ANALYSIS (FIXED VERSION) ===")
        
        # Initialize EDA analyzer
        eda = AirbnbEDA(analysis_state['cleaned_file_path'])
        
        # Load data
        if not eda.load_data():
            return jsonify({'error': 'Failed to load cleaned data for analysis'}), 500
        
        print("✅ Data loaded for EDA")
        
        # Run basic statistics
        eda.basic_statistics()
        
        # Run all analyses with CORRECT method names
        print("Running comprehensive EDA...")
        
        try:
            eda.analyze_property_types()
            print("✅ Property types analysis complete")
        except Exception as e:
            print(f"⚠️ Property types analysis failed: {e}")
        
        try:
            eda.analyze_neighbourhood_listings()
            print("✅ Neighbourhood listings analysis complete")
        except Exception as e:
            print(f"⚠️ Neighbourhood listings analysis failed: {e}")
        
        try:
            eda.analyze_neighbourhood_prices()
            print("✅ Neighbourhood prices analysis complete")
        except Exception as e:
            print(f"⚠️ Neighbourhood prices analysis failed: {e}")
        
        try:
            eda.analyze_construction_year_price()
            print("✅ Construction year analysis complete")
        except Exception as e:
            print(f"⚠️ Construction year analysis failed: {e}")
        
        try:
            eda.analyze_top_hosts()
            print("✅ Top hosts analysis complete")
        except Exception as e:
            print(f"⚠️ Top hosts analysis failed: {e}")
        
        try:
            # FIXED: Use correct method name
            eda.analyze_host_identity_verification()
            print("✅ Host identity verification analysis complete")
        except Exception as e:
            print(f"⚠️ Host identity verification analysis failed: {e}")
        
        try:
            eda.analyze_price_service_fee_correlation()
            print("✅ Price-service fee correlation analysis complete")
        except Exception as e:
            print(f"⚠️ Price-service fee analysis failed: {e}")
        
        try:
            eda.analyze_reviews_by_location_room_type()
            print("✅ Reviews by location analysis complete")
        except Exception as e:
            print(f"⚠️ Reviews by location analysis failed: {e}")
        
        try:
            eda.analyze_host_listings_availability()
            print("✅ Host listings availability analysis complete")
        except Exception as e:
            print(f"⚠️ Host listings availability analysis failed: {e}")
        
        # Generate summary report
        results = eda.generate_summary_report()
        
        # Save results
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        results_path = os.path.join(app.config['PROCESSED_FOLDER'], 
                                  f"eda_results_{timestamp}.json")
        eda.save_results(results_path)
        
        # Update state
        analysis_state['analysis_complete'] = True
        analysis_state['results']['eda_results'] = results
        
        print("✅ EDA analysis complete")
        
        # Prepare summary for response
        summary = {
            'total_records': len(eda.df),
            'total_columns': len(eda.df.columns),
            'analyses_completed': len(results),
            'key_findings': []
        }
        
        # Extract key findings
        if 'property_types' in results:
            top_property = max(results['property_types']['counts'], key=results['property_types']['counts'].get)
            summary['key_findings'].append(f"Most common property type: {top_property}")
        
        if 'neighbourhood_listings' in results:
            top_neighbourhood = max(results['neighbourhood_listings'], key=results['neighbourhood_listings'].get)
            summary['key_findings'].append(f"Highest listing count: {top_neighbourhood}")
        
        if 'price_service_correlation' in results and 'correlation' in results['price_service_correlation']:
            corr = results['price_service_correlation']['correlation']
            summary['key_findings'].append(f"Price-Service Fee correlation: {corr:.3f}")
        
        return jsonify({
            'success': True,
            'message': 'EDA analysis completed successfully!',
            'summary': summary
        })
        
    except Exception as e:
        print(f"❌ EDA analysis error: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        return jsonify({'error': f'EDA analysis failed: {str(e)}'}), 500

@app.route('/api/analyze/visualize', methods=['POST'])
def create_visualizations():
    """Create visualizations"""
    if not analysis_state['analysis_complete']:
        return jsonify({'error': 'No analysis results available. Please run EDA first.'}), 400
    
    try:
        print("=== CREATING VISUALIZATIONS ===")
        
        # Initialize visualizer
        viz = AirbnbVisualizer(analysis_state['cleaned_file_path'])
        
        # Load data
        if not viz.load_data():
            return jsonify({'error': 'Failed to load data for visualization'}), 500
        
        print("✅ Data loaded for visualization")
        
        # Create comprehensive dashboard
        figures = viz.create_comprehensive_dashboard()
        
        # Save all charts
        charts_saved = viz.save_all_charts(app.config['CHARTS_FOLDER'])
        
        # Update state
        analysis_state['visualizations_created'] = True
        analysis_state['results']['charts_created'] = charts_saved
        
        print("✅ Visualizations created successfully")
        
        return jsonify({
            'success': True,
            'message': f'Created {charts_saved} visualizations successfully!',
            'charts_created': charts_saved
        })
        
    except Exception as e:
        print(f"❌ Visualization error: {e}")
        print(f"Traceback: {traceback.format_exc()}")
        return jsonify({'error': f'Visualization creation failed: {str(e)}'}), 500

@app.route('/api/status')
def get_status():
    """Get current analysis status"""
    return jsonify(analysis_state)

@app.route('/api/results')
def get_results():
    """Get analysis results"""
    if 'results' not in analysis_state:
        return jsonify({'error': 'No results available'})
    
    return jsonify(analysis_state['results'])

@app.route('/charts')
def view_charts():
    """View generated charts"""
    if not analysis_state['visualizations_created']:
        return render_template('error.html', 
                             message='No visualizations available. Please run the analysis first.')
    
    # List available chart files
    charts_dir = app.config['CHARTS_FOLDER']
    chart_files = []
    
    if os.path.exists(charts_dir):
        chart_files = [f for f in os.listdir(charts_dir) if f.endswith('.html')]
    
    return render_template('charts.html', chart_files=chart_files)

@app.route('/charts/<filename>')
def view_chart(filename):
    """View specific chart"""
    # Security: only allow HTML files and prevent directory traversal
    if not filename.endswith('.html') or '/' in filename or '\\' in filename:
        return render_template('error.html', message='Invalid chart file')
    
    chart_path = os.path.join(app.config['CHARTS_FOLDER'], filename)
    
    if not os.path.exists(chart_path):
        return render_template('error.html', message='Chart not found')
    
    return send_file(chart_path)

@app.route('/download/<file_type>')
def download_file(file_type):
    """Download generated files"""
    file_path = None
    
    if file_type == 'cleaned_data' and analysis_state['cleaned_file_path']:
        file_path = analysis_state['cleaned_file_path']
    elif file_type == 'eda_results':
        # Find the most recent EDA results file
        results_dir = app.config['PROCESSED_FOLDER']
        if os.path.exists(results_dir):
            json_files = [f for f in os.listdir(results_dir) 
                         if f.startswith('eda_results') and f.endswith('.json')]
            if json_files:
                file_path = os.path.join(results_dir, max(json_files))
    
    if file_path and os.path.exists(file_path):
        return send_file(file_path, as_attachment=True)
    else:
        return jsonify({'error': 'File not found'}), 404

@app.route('/reset', methods=['POST'])
def reset_analysis():
    """Reset all analysis state"""
    global analysis_state
    
    # Reset state
    analysis_state = {
        'data_loaded': False,
        'data_cleaned': False,
        'analysis_complete': False,
        'visualizations_created': False,
        'file_path': None,
        'cleaned_file_path': None,
        'original_filename': None,
        'file_size': None,
        'results': {}
    }
    
    return jsonify({'success': True, 'message': 'Analysis state reset successfully'})

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    return jsonify({'error': 'File too large', 'details': 'Maximum file size is 100MB'}), 413

@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', message='Page not found'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('error.html', message='Internal server error'), 500

if __name__ == '__main__':
    print("🏠 Starting Airbnb Analysis Application - FIXED VERSION")
    print("="*70)
    print("✅ FIXES APPLIED:")
    print("  ✅ Corrected method name: analyze_host_identity_verification()")
    print("  ✅ Enhanced error handling for individual analysis steps")
    print("  ✅ Better debugging output")
    print("  ✅ Graceful handling of failed analysis components")
    print("="*70)
    print("Features:")
    print("  ✅ Enhanced File Upload with Validation")
    print("  ✅ Comprehensive Data Cleaning")
    print("  ✅ Complete Exploratory Data Analysis (FIXED)")
    print("  ✅ Interactive Visualizations")
    print("  ✅ Professional Web Dashboard")
    print("  ✅ Download Functionality")
    print("  ✅ Error Handling & Debugging")
    print("="*70)
    print("🌐 Access the application at: http://localhost:5000")
    print("="*70)
    
    app.run(debug=True, host='0.0.0.0', port=5000)