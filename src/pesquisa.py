from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
import os,subprocess,json,secrets,time
from configuracao import ROOT,cfg,sites
def pesquisar(jobs):
    if not jobs:return {}
    if cfg['demo']:
        from demo import simular
        return simular(jobs,sites)
    import re
    if not re.fullmatch('[a-p]{32}',cfg['extensao']):
        raise ValueError('Informe o ID da extensão local')
    origin='chrome-extension://'+cfg['extensao']
    key='/'+secrets.token_hex(24)
    out={}
    queue=iter(jobs)
    current=None
    done=False
    class Handler(BaseHTTPRequestHandler):
        def setup(self):
            super().setup()
            self.connection.settimeout(3)
        def log_message(self,*a):pass
        def do_POST(self):
            nonlocal current,done
            tamanho=self.headers.get('Content-Length','')
            if self.path!=key or self.headers.get('Origin')!=origin or not tamanho.isdecimal() or len(tamanho)>7 or not 0<int(tamanho)<=1000000:
                return self.send_error(403)
            try:data=json.loads(self.rfile.read(int(tamanho)))
            except (ValueError,OSError):return self.send_error(400)
            if not isinstance(data,dict):return self.send_error(400)
            if data.get('ping') and current:
                srv.ping=True
                self.send_response(200)
                self.send_header('Access-Control-Allow-Origin',origin)
                self.end_headers()
                self.wfile.write(b'{}')
                return
            if current:out[current]=data
            current=next(queue,None)
            done=current is None
            self.send_response(200)
            self.send_header('Access-Control-Allow-Origin',origin)
            self.end_headers()
            self.wfile.write(json.dumps({} if done else dict(nome=current[1],host=sites[current[1]],q=current[0],term=current[2] if len(current)>2 else None)).encode())
    with HTTPServer(('127.0.0.1',0),Handler) as srv:
        srv.timeout=1
        chrome=Path(os.environ['LOCALAPPDATA'])/'Google/Chrome/Application/chrome.exe'
        subprocess.Popen([str(chrome),'--profile-directory='+cfg['perfil'],origin+'/gestor.html#'+str(srv.server_port)+key],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        last=time.monotonic()
        while not done and time.monotonic()-last<cfg['espera']:
            if (ROOT/'parar').exists():raise InterruptedError('Interrupção solicitada')
            before=current
            srv.handle_request()
            if before!=current or current and getattr(srv,'ping',False):
                last=time.monotonic()
                srv.ping=False
    return {j:out.get(j,{'error':'Chrome sem resposta'}) for j in jobs}

