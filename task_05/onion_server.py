import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

# memoria comune
ultimo_token = ""


# SERVER ONION (Porta locale 8080)
class OnionHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"")
        else:
            self.send_response(404)
            self.end_headers()


    def do_POST(self):
        global ultimo_token

        if self.path == '/claim':
            lunghezza = int(self.headers.get('Content-Length', 0))

            corpo_ricevuto = self.rfile.read(lunghezza).decode('utf-8')

            ultimo_token = corpo_ricevuto #memoria condivisa
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"")
        else:
            self.send_response(404)
            self.end_headers()



# SERVER VPN PUBBLICO (Porta aperta 8090)
class VPNHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == '/claim':
            testo_da_inviare = ultimo_token

            self.send_response(200) #ok
            self.send_header('Content-Type', 'text/plain')
            self.end_headers()
            self.wfile.write(testo_da_inviare.encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()


# avvio server Onion e server VPN in due thread separati
def avvia_server_onion():
    # Assegnazione all'interfaccia protetta di loopback
    HTTPServer.allow_reuse_address = True
    server = HTTPServer(('127.0.0.1', 8080), OnionHandler)
    print("Server Onion in ascolto su 127.0.0.1:8080...")
    server.serve_forever()

def avvia_server_vpn():
    # Assegnazione a tutte le interfacce per essere visibile sulla VPN
    HTTPServer.allow_reuse_address = True
    server = HTTPServer(('0.0.0.0', 8090), VPNHandler)
    print("Server VPN pubblico in ascolto su 0.0.0.0:8090...")
    server.serve_forever()


if __name__ == '__main__':
    # Creo due thread per farli girare simultaneamente senza bloccarsi
    thread_onion = threading.Thread(target=avvia_server_onion)
    thread_vpn = threading.Thread(target=avvia_server_vpn)

    #Avvio entrambi
    thread_onion.start()
    thread_vpn.start()

    # Il programma principale attende che i thread finiscano (cioè all'infinito)
    thread_onion.join()
    thread_vpn.join()
