import os
import json
import requests
from datetime import datetime

class ContentAnalyzer:
    def __init__(self):
        # Ollama configuration
        self.ollama_url = os.getenv('OLLAMA_URL', 'http://localhost:11434/api/generate')
        self.model = os.getenv('OLLAMA_MODEL', 'llama2')
        
        # Test connection to Ollama
        try:
            response = requests.get('http://localhost:11434/api/tags')
            if response.status_code == 200:
                print("Ollama connection successful")
            else:
                print("Warning: Could not connect to Ollama")
        except:
            print("Warning: Ollama not available, will use fallback methods")
    
    def _call_ollama(self, prompt, max_tokens=500):
        """Call Ollama model with prompt"""
        try:
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3,
                    "max_tokens": max_tokens
                }
            }
            
            response = requests.post(self.ollama_url, json=payload)
            response.raise_for_status()
            
            result = response.json()
            return result.get('response', '').strip()
        except Exception as e:
            print(f"Ollama call failed: {str(e)}")
            return None
    
    def enhance_data(self, raw_data, instructions=""):
        """Enhance raw data with LLM-powered analysis"""
        try:
            # Convert data to string for LLM processing
            content_str = self._data_to_string(raw_data)
            
            # Generate summary
            summary = self._generate_summary(content_str)
            
            # Extract keywords
            keywords = self._extract_keywords(content_str)
            
            # Add enhanced data to raw data
            enhanced_data = raw_data.copy()
            enhanced_data['summary'] = summary
            enhanced_data['keywords'] = keywords
            
            # Apply specific instructions if provided
            if instructions:
                enhanced_data['custom_analysis'] = self._apply_instructions(content_str, instructions)
            
            return enhanced_data
        except Exception as e:
            # Return raw data if enhancement fails
            print(f"Enhancement failed: {str(e)}")
            return raw_data
    
    def _data_to_string(self, data):
        """Convert data dictionary to string"""
        if isinstance(data, str):
            return data
        elif isinstance(data, dict):
            return json.dumps(data, indent=2)
        else:
            return str(data)
    
    def _generate_summary(self, content):
        """Generate summary using Ollama"""
        try:
            # Limit content length to avoid token limits
            if len(content) > 3000:
                content = content[:3000]
            
            prompt = f"Please provide a concise summary of the following content:\n\n{content}\n\nSummary:"
            result = self._call_ollama(prompt)
            
            return result if result else "Summary could not be generated."
        except Exception as e:
            print(f"Summary generation failed: {str(e)}")
            return "Summary could not be generated."
    
    def _extract_keywords(self, content):
        """Extract keywords using Ollama"""
        try:
            # Limit content length to avoid token limits
            if len(content) > 2000:
                content = content[:2000]
            
            prompt = f"Please extract the most important keywords from the following content. Return them as a comma-separated list:\n\n{content}\n\nKeywords:"
            result = self._call_ollama(prompt)
            
            if result:
                keywords = [kw.strip() for kw in result.split(',') if kw.strip()]
                return keywords[:10]  # Limit to 10 keywords
            else:
                return []
        except Exception as e:
            print(f"Keyword extraction failed: {str(e)}")
            return []
    
    def _apply_instructions(self, content, instructions):
        """Apply custom instructions using Ollama"""
        try:
            # Limit content length
            if len(content) > 2000:
                content = content[:2000]
            
            prompt = f"Content:\n{content}\n\nInstructions:\n{instructions}\n\nResponse:"
            result = self._call_ollama(prompt)
            
            return result if result else "Custom analysis could not be generated."
        except Exception as e:
            print(f"Custom instruction processing failed: {str(e)}")
            return "Custom analysis could not be generated."
    
    def get_current_time(self):
        """Get current timestamp"""
        return datetime.now()