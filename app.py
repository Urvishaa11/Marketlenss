from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import os
from dotenv import load_dotenv
import json
import logging
from scraper import WebScraper
from grok_client import GrokClient

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize services
scraper = WebScraper()
grok_client = GrokClient(api_key=os.getenv('GROK_API_KEY'))

# Store conversation context per session
conversation_contexts = {}

@app.route('/')
def index():
    """Serve the main application"""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_competitor():
    """
    Main endpoint for competitor analysis
    Handles both initial URL analysis and follow-up questions
    """
    try:
        data = request.get_json()
        url = data.get('url', '').strip()
        question = data.get('question', '').strip()
        session_id = data.get('session_id', 'default')
        
        if not url and not question:
            return jsonify({
                'error': 'Either URL or question is required',
                'type': 'validation_error'
            }), 400
        
        # Handle new URL analysis
        if url:
            logger.info(f"Analyzing new competitor: {url}")
            
            # Scrape website content
            scraped_data = scraper.scrape_website(url)
            if scraped_data.get('error'):
                return jsonify({
                    'error': f"Failed to scrape website: {scraped_data['error']}",
                    'type': 'scraping_error'
                }), 400
            
            # Generate comprehensive analysis
            analysis = grok_client.analyze_competitor(scraped_data, url)
            if analysis.get('error'):
                return jsonify({
                    'error': f"AI analysis failed: {analysis['error']}",
                    'type': 'ai_error'
                }), 500
            
            # Store context for follow-up questions
            conversation_contexts[session_id] = {
                'url': url,
                'scraped_data': scraped_data,
                'analysis': analysis
            }
            
            return jsonify({
                'type': 'analysis',
                'data': analysis,
                'url': url
            })
        
        # Handle follow-up questions
        elif question:
            context = conversation_contexts.get(session_id)
            if not context:
                return jsonify({
                    'error': 'No previous analysis found. Please analyze a URL first.',
                    'type': 'context_error'
                }), 400
            
            logger.info(f"Follow-up question: {question}")
            
            # Get targeted response based on question and context
            response = grok_client.answer_followup(
                question, 
                context['analysis'], 
                context['scraped_data'],
                context['url']
            )
            
            if response.get('error'):
                return jsonify({
                    'error': f"Failed to answer question: {response['error']}",
                    'type': 'ai_error'
                }), 500
            
            return jsonify({
                'type': 'followup',
                'data': response,
                'question': question
            })
    
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({
            'error': 'Internal server error',
            'type': 'server_error'
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    # Check for required environment variables
    if not os.getenv('GROK_API_KEY'):
        logger.error("GROK_API_KEY environment variable is required")
        exit(1)
    
    app.run(debug=True, host='0.0.0.0', port=5000)