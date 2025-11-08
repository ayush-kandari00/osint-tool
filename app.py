from flask import Flask, render_template, request, jsonify
import requests
import subprocess
import json
import os

app = Flask(__name__)

class OSINTTool:
    def __init__(self):
        self.numverify_key = "66e0f555f2cbf04570bfc2efc836c0a6"
    
    def validate_phone_number(self, number):
        """
        Validate phone number using NumVerify API
        """
        try:
            url = f"http://apilayer.net/api/validate?access_key={self.numverify_key}&number={number}&format=1"
            
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("success") is False:
                return {
                    "success": False,
                    "error": data.get("error", {}).get("info", "API Error")
                }
            
            return {
                "success": True,
                "data": {
                    "valid": data.get('valid', False),
                    "number": data.get('number', ''),
                    "local_format": data.get('local_format', ''),
                    "international_format": data.get('international_format', ''),
                    "country_prefix": data.get('country_prefix', ''),
                    "country_code": data.get('country_code', ''),
                    "country_name": data.get('country_name', ''),
                    "location": data.get('location', ''),
                    "carrier": data.get('carrier', ''),
                    "line_type": data.get('line_type', '')
                }
            }
            
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": f"Network error: {str(e)}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Unexpected error: {str(e)}"
            }
    
    def search_username(self, username):
        """
        Search for username across social media platforms using Sherlock
        """
        try:
            # Run sherlock with timeout (2 minutes)
            result = subprocess.run(
                ['sherlock', '--timeout', '10', '--print-found', '--no-color', username],
                capture_output=True, 
                text=True, 
                timeout=120,
                cwd=os.getcwd()
            )
            
            if result.returncode == 0:
                platforms = self._parse_sherlock_output(result.stdout)
                return {
                    "success": True,
                    "username": username,
                    "platforms_found": len(platforms),
                    "platforms": platforms
                }
            else:
                return {
                    "success": False,
                    "error": f"Sherlock error: {result.stderr}"
                }
                
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Search timed out after 2 minutes"
            }
        except FileNotFoundError:
            return {
                "success": False,
                "error": "Sherlock not found. Please install it: pip install sherlock-project"
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Search failed: {str(e)}"
            }
    
    def _parse_sherlock_output(self, output):
        """
        Parse Sherlock command output into structured data
        """
        platforms = []
        lines = output.strip().split('\n')
        
        for line in lines:
            if 'found:' in line.lower() and 'http' in line:
                try:
                    # Extract platform name and URL
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        platform = parts[0].strip()
                        url = parts[1].strip()
                        
                        # Clean up platform name
                        platform = platform.replace('[+]', '').strip()
                        
                        platforms.append({
                            "platform": platform,
                            "url": url,
                            "icon": self._get_platform_icon(platform)
                        })
                except Exception:
                    continue
        
        return platforms
    
    def _get_platform_icon(self, platform):
        """
        Get appropriate icon for platform
        """
        icons = {
            'twitter': '🐦',
            'facebook': '📘',
            'instagram': '📸',
            'linkedin': '💼',
            'github': '🐙',
            'youtube': '📺',
            'reddit': '👾',
            'pinterest': '📌',
            'tumblr': '📝',
            'snapchat': '👻',
            'tiktok': '🎵'
        }
        
        platform_lower = platform.lower()
        for key, icon in icons.items():
            if key in platform_lower:
                return icon
        
        return '🔗'

# Initialize OSINT tool
osint_tool = OSINTTool()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/validate-phone', methods=['POST'])
def api_validate_phone():
    """API endpoint for phone validation"""
    try:
        data = request.get_json()
        
        if not data or 'number' not in data:
            return jsonify({
                "success": False,
                "error": "Phone number is required"
            }), 400
        
        number = data['number'].strip()
        
        if not number:
            return jsonify({
                "success": False,
                "error": "Phone number cannot be empty"
            }), 400
        
        # Validate phone number
        result = osint_tool.validate_phone_number(number)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/api/search-username', methods=['POST'])
def api_search_username():
    """API endpoint for username search"""
    try:
        data = request.get_json()
        
        if not data or 'username' not in data:
            return jsonify({
                "success": False,
                "error": "Username is required"
            }), 400
        
        username = data['username'].strip()
        
        if not username:
            return jsonify({
                "success": False,
                "error": "Username cannot be empty"
            }), 400
        
        # Search for username
        result = osint_tool.search_username(username)
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": f"Server error: {str(e)}"
        }), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "OSINT Multi-Tool",
        "version": "1.0.0"
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    print("🚀 Starting OSINT Multi-Tool Server...")
    print("📞 Phone Validation: Available")
    print("🔍 Username Search: Available")
    print("🌐 Web Interface: http://localhost:5000")
    print("🔧 Debug Mode: ON")
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )