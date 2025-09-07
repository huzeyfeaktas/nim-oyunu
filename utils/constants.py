# --- Renkler (Tema) ---
PRIMARY_COLOR = "blue"
SECONDARY_COLOR = "green"
BUTTON_HOVER_COLOR = "blue700"
TEXT_COLOR = "black"

# --- Oyun Portları ---
GAME_PORTS = {
    "Nim": 5555,
    "Mancala": 5556,
    "Dots and Boxes": 5557,
    "Connect Four": 5558,
    "Battleship": 5559,
}

# --- Oyun Modları ---
SINGLE_PLAYER = "single"
MULTI_PLAYER = "multiplayer"

# --- Oyun Sabitleri ---
# Nim
NIM_MAX_STONES = 3
NIM_INITIAL_PILES = [3, 5, 7]

# Mancala
MANCALA_PITS = 6
MANCALA_STONES = 4

# Dots and Boxes
DOTS_GRID_SIZE = 5
DOTS_BOX_SIZE = 50

# Connect Four
CONNECT_FOUR_ROWS = 6
CONNECT_FOUR_COLS = 7
CONNECT_FOUR_WIN_LENGTH = 4

# Battleship
BATTLESHIP_GRID_SIZE = 10
BATTLESHIP_SHIPS = {
    "Carrier": 5,
    "Battleship": 4,
    "Cruiser": 3,
    "Submarine": 3,
    "Destroyer": 2
}

# --- Ağ Sabitleri ---
BUFFER_SIZE = 4096
CONNECTION_TIMEOUT = 5
RECONNECT_ATTEMPTS = 3

# --- UI Sabitleri ---
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
BUTTON_WIDTH = 250
BUTTON_HEIGHT = 60
DIALOG_WIDTH = 400
DIALOG_HEIGHT = 300

# --- Hata Mesajları ---
ERROR_MESSAGES = {
    "connection_failed": "Bağlantı kurulamadı!",
    "server_error": "Sunucu hatası oluştu!",
    "invalid_move": "Geçersiz hamle!",
    "game_full": "Oyun dolu!",
    "disconnected": "Bağlantı koptu!",
    "timeout": "Bağlantı zaman aşımına uğradı!"
}

# --- Başarı Mesajları ---
SUCCESS_MESSAGES = {
    "connected": "Bağlantı başarılı!",
    "move_sent": "Hamle gönderildi!",
    "game_started": "Oyun başladı!",
    "game_won": "Tebrikler! Kazandınız!",
    "game_lost": "Maalesef kaybettiniz!"
} 