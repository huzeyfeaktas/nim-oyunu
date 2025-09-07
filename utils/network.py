import socket
import threading
import json
from .constants import GAME_PORTS

class NetworkManager:
    def __init__(self):
        self.server_socket = None
        self.client_socket = None
        self.is_server = False
        self.connection_link = ""
        self.game_started = False

    def start_server(self, game_name, page, on_connection_established):
        """Sunucuyu başlatır"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.bind(('', GAME_PORTS[game_name]))
            self.server_socket.listen(1)
            self.is_server = True
            
            # Bağlantı bilgilerini göster
            host_name = socket.gethostname()
            host_ip = socket.gethostbyname(host_name)
            self.connection_link = f"{host_ip}:{GAME_PORTS[game_name]}"
            
            # Bağlantı kabul etme işlemini ayrı bir thread'de başlat
            accept_thread = threading.Thread(
                target=self._accept_connections,
                args=(page, on_connection_established)
            )
            accept_thread.daemon = True
            accept_thread.start()
            
            return True
        except Exception as e:
            print(f"Sunucu başlatma hatası: {e}")
            return False

    def start_client(self, ip, port, page, on_connection_established):
        """Sunucuya bağlanır"""
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((ip, port))
            self.is_server = False
            self.game_started = True
            
            # Veri alma işlemini başlat
            receive_thread = threading.Thread(
                target=self._receive_data,
                args=(page,)
            )
            receive_thread.daemon = True
            receive_thread.start()
            
            on_connection_established(page)
            return True
        except Exception as e:
            print(f"Sunucuya bağlanma hatası: {e}")
            return False

    def _accept_connections(self, page, on_connection_established):
        """Bağlantıları kabul eder"""
        try:
            print("Bağlantı bekleniyor...")
            self.client_socket, _ = self.server_socket.accept()
            print("Bağlantı kabul edildi!")
            self.game_started = True
            
            # Veri alma işlemini başlat
            receive_thread = threading.Thread(
                target=self._receive_data,
                args=(page,)
            )
            receive_thread.daemon = True
            receive_thread.start()
            
            on_connection_established(page)
        except Exception as e:
            print(f"Bağlantı kabul hatası: {e}")

    def _receive_data(self, page):
        """Veri alır"""
        try:
            while self.game_started:
                data = self.client_socket.recv(4096).decode()
                if not data:
                    break
                # Veri işleme callback'i çağır
                self._handle_received_data(data, page)
        except Exception as e:
            print(f"Veri alma hatası: {e}")
        finally:
            self.disconnect()

    def _handle_received_data(self, data, page):
        """Alınan veriyi işler"""
        try:
            message = json.loads(data)
            if message["type"] == "game_state":
                # Oyun durumunu güncelle
                if hasattr(page, "current_game"):
                    page.current_game.set_game_state(message["data"])
                    page.current_game.update_ui(page)
            elif message["type"] == "chat":
                # Sohbet mesajını göster
                page.show_snack_bar(
                    ft.SnackBar(
                        content=ft.Text(f"Rakip: {message['data']}"),
                        bgcolor="blue"
                    )
                )
        except Exception as e:
            print(f"Veri işleme hatası: {e}")

    def send_data(self, data):
        """Veri gönderir"""
        try:
            if self.client_socket:
                self.client_socket.send(json.dumps(data).encode())
        except Exception as e:
            print(f"Veri gönderme hatası: {e}")

    def disconnect(self):
        """Bağlantıyı kapatır"""
        self.game_started = False
        try:
            if self.server_socket:
                self.server_socket.close()
            if self.client_socket:
                self.client_socket.close()
        except Exception as e:
            print(f"Bağlantı kapatma hatası: {e}")
        finally:
            self.server_socket = None
            self.client_socket = None
            self.is_server = False
            self.connection_link = "" 