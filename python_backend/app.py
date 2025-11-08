from flask import Flask, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
from datetime import datetime
from scraper import WebScraper
from analyzer import ContentAnalyzer

# Load environment variables
load_dotenv()

# Create Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize services
scraper = WebScraper()
try:
    analyzer = ContentAnalyzer()
except Exception as e:
    print(f"Warning: Could not initialize ContentAnalyzer: {e}")
    analyzer = None

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'OK',
        'message': 'Web Data Agent SaaS is running',
        'language': 'Python',
        'llm_backend': 'Ollama' if analyzer else 'None'
    }), 200

@app.route('/api/data-agent/process', methods=['POST'])
def process_data_request():
    """Process a data extraction request"""
    try:
        # Get request data
        data = request.get_json()
        
        # Validate request
        if not data or 'url' not in data:
            return jsonify({'error': 'URL is required'}), 400
        
        url = data.get('url')
        data_type = data.get('dataType', 'default')
        format_type = data.get('format', 'json')
        selectors = data.get('selectors', {})
        instructions = data.get('instructions', '')
        
        # Scrape the website
        raw_data = scraper.scrape(url, data_type, selectors)
        
        # Analyze and enhance the data with LLM if available
        if analyzer:
            enhanced_data = analyzer.enhance_data(raw_data, instructions)
        else:
            # Fallback: return raw data with basic enhancements
            enhanced_data = raw_data
            enhanced_data['summary'] = 'LLM analysis not available - raw data only'
            enhanced_data['keywords'] = []
        
        # Return the result
        return jsonify({
            'success': True,
            'data': enhanced_data,
            'metadata': {
                'url': url,
                'dataType': data_type,
                'format': format_type,
                'extractedAt': str(datetime.now()),
                'llm_analysis': analyzer is not None
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Failed to process data request',
            'message': str(e)
        }), 500

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Route not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)