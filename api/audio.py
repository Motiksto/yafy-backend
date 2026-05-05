from http.server import BaseHTTPRequestHandler
import json
import yt_dlp

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            # РџРѕР»СѓС‡Р°РµРј videoId РёР· URL
            video_id = self.path.split('/')[-1]
            
            if not video_id:
                self.send_error(400, "Video ID is required")
                return
            
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            
            # РќР°СЃС‚СЂРѕР№РєРё yt-dlp РґР»СЏ РёР·РІР»РµС‡РµРЅРёСЏ С‚РѕР»СЊРєРѕ Р°СѓРґРёРѕ
            ydl_opts = {
                'format': 'bestaudio/best',
                'quiet': True,
                'no_warnings': True,
                'extract_flat': False,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(video_url, download=False)
                
                # РС‰РµРј Р»СѓС‡С€РёР№ Р°СѓРґРёРѕ С„РѕСЂРјР°С‚
                audio_url = None
                for format in info.get('formats', []):
                    if format.get('acodec') != 'none' and format.get('vcodec') == 'none':
                        audio_url = format.get('url')
                        break
                
                if not audio_url and info.get('url'):
                    audio_url = info['url']
                
                if audio_url:
                    response = {
                        'status': 'success',
                        'url': audio_url,
                        'title': info.get('title', ''),
                        'duration': info.get('duration', 0)
                    }
                    
                    self.send_response(200)
                    self.send_header('Content-type', 'application/json')
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.end_headers()
                    self.wfile.write(json.dumps(response).encode())
                else:
                    self.send_error(404, "Audio URL not found")
                    
        except Exception as e:
            self.send_response(500)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            error_response = {
                'status': 'error',
                'message': str(e)
            }
            self.wfile.write(json.dumps(error_response).encode())
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()