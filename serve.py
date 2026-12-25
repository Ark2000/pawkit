# serve.py [port]: shows this kit and the games in the folders next to it under
# the same addresses as online, so /pawpile/ is ../pawpile/docs.
import sys,os
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
class Handler(SimpleHTTPRequestHandler):
    def translate_path(self,path):
        game,_,rest=path.split('?')[0].lstrip('/').partition('/')
        self.directory=os.path.join(root,os.path.basename(game),'docs')
        return super().translate_path('/'+rest)
    def end_headers(self):self.send_header('Cache-Control','no-cache');super().end_headers()
    def log_message(self,*_):pass
class Server(ThreadingHTTPServer):request_queue_size=128
if __name__=='__main__':
    port=int(sys.argv[1]) if len(sys.argv)>1 else 8123;print(f'http://127.0.0.1:{port}/pawpile/');Server(('127.0.0.1',port),Handler).serve_forever()
