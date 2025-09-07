import flet
import pygame
import socket
import threading
import logging
import json
import os
import time
import random
import csv
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
from game_statistics import GameStatistics  # GameStatistics sınıfını import et

# Loglama yapılandırması
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('game.log'),
        logging.StreamHandler()
    ]
)

class GameMode(Enum):
    SINGLE_PLAYER = "single_player"
    MULTIPLAYER = "multiplayer"
    TEST_MODE = "test_mode"

class PlayerRole(Enum):
    HOST = "host"
    CLIENT = "client"
    SPECTATOR = "spectator"

class GameState(Enum):
    WAITING = "waiting"
    PLAYING = "playing"
    PAUSED = "paused"
    FINISHED = "finished"

@dataclass
class GameStatus:
    mode: GameMode
    state: GameState
    current_game: str
    current_player: str
    winner: Optional[str] = None
    score: Dict[str, int] = None
    moves: List[Dict] = None
    start_time: float = None
    end_time: float = None

class ThemeManager:
    def __init__(self, app):
        self.app = app
        self.logger = logging.getLogger("ThemeManager")
        self.theme = {
            "primary": "blue",
            "secondary": "green",
            "error": "red",
            "background": "white",
            "text": "black"
        }
        
    def initialize(self):
        """Tema yöneticisini başlatır."""
        try:
            self.logger.info("Tema yöneticisi başlatılıyor...")
            # Tema ayarlarını yükle
            self.load_theme()
            self.logger.info("Tema yöneticisi başarıyla başlatıldı.")
        except Exception as e:
            self.logger.error(f"Tema yöneticisi başlatma hatası: {str(e)}")
            raise

    def load_theme(self):
        """Tema ayarlarını yükler."""
        try:
            if os.path.exists("theme.json"):
                with open("theme.json", "r") as f:
                    self.theme.update(json.load(f))
        except Exception as e:
            self.logger.error(f"Tema yükleme hatası: {str(e)}")

    def save_theme(self):
        """Tema ayarlarını kaydeder."""
        try:
            with open("theme.json", "w") as f:
                json.dump(self.theme, f, indent=4)
        except Exception as e:
            self.logger.error(f"Tema kaydetme hatası: {str(e)}")

class AudioManager:
    def __init__(self, app):
        self.app = app
        self.logger = logging.getLogger("AudioManager")
        self.sounds = {}
        
    def initialize(self):
        """Ses yöneticisini başlatır."""
        try:
            self.logger.info("Ses yöneticisi başlatılıyor...")
            pygame.mixer.init()
            self.load_sounds()
            self.logger.info("Ses yöneticisi başarıyla başlatıldı.")
        except Exception as e:
            self.logger.error(f"Ses yöneticisi başlatma hatası: {str(e)}")
            raise

    def load_sounds(self):
        """Ses dosyalarını yükler."""
        try:
            sound_files = {
                "click": "sounds/click.wav",
                "win": "sounds/win.wav",
                "lose": "sounds/lose.wav",
                "draw": "sounds/draw.wav"
            }
            
            for name, path in sound_files.items():
                if os.path.exists(path):
                    self.sounds[name] = pygame.mixer.Sound(path)
        except Exception as e:
            self.logger.error(f"Ses yükleme hatası: {str(e)}")

    def play_sound(self, sound_name: str):
        """Ses çalar."""
        try:
            if sound_name in self.sounds:
                self.sounds[sound_name].play()
        except Exception as e:
            self.logger.error(f"Ses çalma hatası: {str(e)}")

class NetworkManager:
    def __init__(self, app):
        self.app = app
        self.logger = logging.getLogger("NetworkManager")
        self.server_socket = None
        self.client_socket = None
        
    def initialize(self):
        """Ağ yöneticisini başlatır."""
        try:
            self.logger.info("Ağ yöneticisi başlatılıyor...")
            self.logger.info("Ağ yöneticisi başarıyla başlatıldı.")
        except Exception as e:
            self.logger.error(f"Ağ yöneticisi başlatma hatası: {str(e)}")
            raise

class GameManager:
    def __init__(self, app):
        self.app = app
        self.logger = logging.getLogger("GameManager")
        
    def initialize(self):
        """Oyun yöneticisini başlatır."""
        try:
            self.logger.info("Oyun yöneticisi başlatılıyor...")
            self.logger.info("Oyun yöneticisi başarıyla başlatıldı.")
        except Exception as e:
            self.logger.error(f"Oyun yöneticisi başlatma hatası: {str(e)}")
            raise

    def start_game(self, game: str, mode: GameMode):
        """Oyunu başlatır."""
        try:
            self.logger.info(f"Oyun başlatılıyor: {game} - {mode}")
            # Oyun başlatma mantığı
        except Exception as e:
            self.logger.error(f"Oyun başlatma hatası: {str(e)}")
            raise

class AchievementManager:
    def __init__(self, app):
        self.app = app
        self.logger = logging.getLogger("AchievementManager")
        
    def initialize(self):
        """Başarı yöneticisini başlatır."""
        try:
            self.logger.info("Başarı yöneticisi başlatılıyor...")
            self.logger.info("Başarı yöneticisi başarıyla başlatıldı.")
        except Exception as e:
            self.logger.error(f"Başarı yöneticisi başlatma hatası: {str(e)}")
            raise

    def show_achievements(self):
        """Başarıları gösterir."""
        try:
            self.app.page.clean()
            # Başarıları göster
            self.app.page.add(
                flet.Column([
                    flet.Text("Başarılar", size=32, weight=flet.FontWeight.BOLD),
                    flet.Divider(),
                    # Başarı listesi
                ])
            )
            self.app.page.update()
        except Exception as e:
            self.logger.error(f"Başarı gösterme hatası: {str(e)}")
            self.app.show_error(str(e))

class SettingsManager:
    def __init__(self, app):
        self.app = app
        self.logger = logging.getLogger("SettingsManager")
        
    def initialize(self):
        """Ayar yöneticisini başlatır."""
        try:
            self.logger.info("Ayar yöneticisi başlatılıyor...")
            self.logger.info("Ayar yöneticisi başarıyla başlatıldı.")
        except Exception as e:
            self.logger.error(f"Ayar yöneticisi başlatma hatası: {str(e)}")
            raise

    def show_settings(self):
        """Ayarları gösterir."""
        try:
            self.app.page.clean()
            # Ayarları göster
            self.app.page.add(
                flet.Column([
                    flet.Text("Ayarlar", size=32, weight=flet.FontWeight.BOLD),
                    flet.Divider(),
                    # Ayar seçenekleri
                ])
            )
            self.app.page.update()
        except Exception as e:
            self.logger.error(f"Ayar gösterme hatası: {str(e)}")
            self.app.show_error(str(e))

class HelpManager:
    def __init__(self, app):
        self.app = app
        self.logger = logging.getLogger("HelpManager")
        
    def initialize(self):
        """Yardım yöneticisini başlatır."""
        try:
            self.logger.info("Yardım yöneticisi başlatılıyor...")
            self.logger.info("Yardım yöneticisi başarıyla başlatıldı.")
        except Exception as e:
            self.logger.error(f"Yardım yöneticisi başlatma hatası: {str(e)}")
            raise

    def show_help_center(self):
        """Yardım merkezini gösterir."""
        try:
            self.app.page.clean()
            # Yardım merkezini göster
            self.app.page.add(
                flet.Column([
                    flet.Text("Yardım Merkezi", size=32, weight=flet.FontWeight.BOLD),
                    flet.Divider(),
                    # Yardım içeriği
                ])
            )
            self.app.page.update()
        except Exception as e:
            self.logger.error(f"Yardım gösterme hatası: {str(e)}")
            self.app.show_error(str(e))

class LocalizationManager:
    def __init__(self, app):
        self.app = app
        self.logger = logging.getLogger("LocalizationManager")
        self.translations = {
            "tr": {
                "main_menu": "Ana Menü",
                "settings": "Ayarlar",
                "statistics": "İstatistikler",
                "achievements": "Başarılar",
                "help": "Yardım",
                "back": "Geri",
                "single_player": "Tek Oyunculu",
                "multiplayer": "Çok Oyunculu",
                "test_mode": "Test Modu",
                "select_mode": "Mod Seçin",
                "nim": "Nim",
                "mancala": "Mancala",
                "dots_and_boxes": "Nokta ve Kutular",
                "connect_four": "Dört Taş",
                "battleship": "Amiral Battı",
                "tic_tac_toe": "Tic Tac Toe",
                "reversi": "Reversi"
            }
        }
        self.current_language = "tr"
        
    def initialize(self):
        """Yerelleştirme yöneticisini başlatır."""
        try:
            self.logger.info("Yerelleştirme yöneticisi başlatılıyor...")
            self.load_translations()
            self.logger.info("Yerelleştirme yöneticisi başarıyla başlatıldı.")
        except Exception as e:
            self.logger.error(f"Yerelleştirme yöneticisi başlatma hatası: {str(e)}")
            raise

    def load_translations(self):
        """Çevirileri yükler."""
        try:
            if os.path.exists("translations.json"):
                with open("translations.json", "r", encoding="utf-8") as f:
                    self.translations.update(json.load(f))
        except Exception as e:
            self.logger.error(f"Çeviri yükleme hatası: {str(e)}")

    def get_text(self, key: str) -> str:
        """Çeviri metnini alır."""
        try:
            return self.translations[self.current_language].get(key, key)
        except Exception as e:
            self.logger.error(f"Çeviri alma hatası: {str(e)}")
            return key

class MultiGameApp:
    def __init__(self):
        self.page = None
        self.game_status = None
        self.managers = {}
        
        # Yöneticileri başlat
        self._initialize_managers()
        
        # Tema ayarlarını yöneticiden al
        self.theme = self.managers["theme"].theme

    def _initialize_managers(self):
        """Yöneticileri başlatır."""
        try:
            # Tema yöneticisi
            self.managers["theme"] = ThemeManager(self)
            
            # Ses yöneticisi
            self.managers["audio"] = AudioManager(self)
            
            # Ağ yöneticisi
            self.managers["network"] = NetworkManager(self)
            
            # Oyun yöneticisi
            self.managers["game"] = GameManager(self)
            
            # Başarı yöneticisi
            self.managers["achievement"] = AchievementManager(self)
            
            # İstatistik yöneticisi
            self.managers["statistics"] = StatisticsManager(self)
            
            # Ayar yöneticisi
            self.managers["settings"] = SettingsManager(self)
            
            # Yardım yöneticisi
            self.managers["help"] = HelpManager(self)
            
            # Yerelleştirme yöneticisi
            self.managers["localization"] = LocalizationManager(self)
            
            # Yöneticileri başlat
            for manager in self.managers.values():
                manager.initialize()
            
        except Exception as e:
            logging.error(f"Yönetici başlatma hatası: {str(e)}")

    def main(self, page: flet.Page):
        """Ana uygulama döngüsü."""
        try:
            self.page = page
            
            # Sayfa ayarları
            self.page.title = "Multi Game App"
            self.page.window_width = 1280
            self.page.window_height = 720
            self.page.window_resizable = True
            self.page.window_maximizable = True
            self.page.theme_mode = "light"
            self.page.padding = 20
            
            # Ana menüyü göster
            self.show_main_menu()
            
        except Exception as e:
            logging.error(f"Ana uygulama hatası: {str(e)}")

    def show_main_menu(self):
        """Ana menüyü gösterir."""
        try:
            self.page.clean()
            
            # Başlık
            title = flet.Text(
                self.managers["localization"].get_text("main_menu"),
                size=32,
                weight=flet.FontWeight.BOLD,
                color=self.theme["primary"]
            )
            
            # Oyun butonları
            game_buttons = flet.Column(
                [
                    self.create_game_button("nim"),
                    self.create_game_button("mancala"),
                    self.create_game_button("dots_and_boxes"),
                    self.create_game_button("connect_four"),
                    self.create_game_button("battleship"),
                    self.create_game_button("tic_tac_toe"),
                    self.create_game_button("reversi")
                ],
                spacing=10
            )
            
            # Ayarlar butonu
            settings_button = create_styled_button(
                self.managers["localization"].get_text("settings"),
                lambda e: self.managers["settings"].show_settings(),
                self.theme["primary"]
            )
            
            # İstatistikler butonu
            statistics_button = create_styled_button(
                self.managers["localization"].get_text("statistics"),
                lambda e: self.managers["statistics"].show_statistics(),
                self.theme["primary"]
            )
            
            # Başarılar butonu
            achievements_button = create_styled_button(
                self.managers["localization"].get_text("achievements"),
                lambda e: self.managers["achievement"].show_achievements(),
                self.theme["primary"]
            )
            
            # Yardım butonu
            help_button = create_styled_button(
                self.managers["localization"].get_text("help"),
                lambda e: self.managers["help"].show_help_center(),
                self.theme["primary"]
            )
            
            # Ana düzen
            self.page.add(
                flet.Column(
                    [
                        title,
                        flet.Divider(),
                        game_buttons,
                        flet.Divider(),
                        flet.Row(
                            [
                                settings_button,
                                statistics_button,
                                achievements_button,
                                help_button
                            ],
                            alignment=flet.MainAxisAlignment.CENTER,
                            spacing=10
                        )
                    ],
                    alignment=flet.MainAxisAlignment.CENTER,
                    spacing=20
                )
            )
            self.page.update()
            
        except Exception as e:
            logging.error(f"Ana menü gösterme hatası: {str(e)}")

    def create_game_button(self, game: str) -> flet.ElevatedButton:
        """Oyun butonu oluşturur."""
        return create_styled_button(
            self.managers["localization"].get_text(game),
            lambda e: self.show_game_modes(game),
            self.theme["primary"]
        )

    def show_game_modes(self, game: str):
        """Oyun modlarını gösterir."""
        try:
            self.page.clean()
            
            # Başlık
            title = flet.Text(
                self.managers["localization"].get_text("select_mode"),
                size=32,
                weight=flet.FontWeight.BOLD,
                color=self.theme["primary"]
            )
            
            # Mod butonları
            mode_buttons = flet.Column(
                [
                    create_styled_button(
                        self.managers["localization"].get_text("single_player"),
                        lambda e: self.start_game(game, GameMode.SINGLE_PLAYER),
                        self.theme["primary"]
                    ),
                    create_styled_button(
                        self.managers["localization"].get_text("multiplayer"),
                        lambda e: self.start_game(game, GameMode.MULTIPLAYER),
                        self.theme["primary"]
                    ),
                    create_styled_button(
                        self.managers["localization"].get_text("test_mode"),
                        lambda e: self.start_game(game, GameMode.TEST_MODE),
                        self.theme["primary"]
                    )
                ],
                spacing=10
            )
            
            # Geri butonu
            back_button = create_styled_button(
                self.managers["localization"].get_text("back"),
                lambda e: self.show_main_menu(),
                self.theme["error"]
            )
            
            # Ana düzen
            self.page.add(
                flet.Column(
                    [
                        title,
                        flet.Divider(),
                        mode_buttons,
                        flet.Divider(),
                        back_button
                    ],
                    alignment=flet.MainAxisAlignment.CENTER,
                    spacing=20
                )
            )
            self.page.update()
            
        except Exception as e:
            logging.error(f"Oyun modu gösterme hatası: {str(e)}")

    def start_game(self, game: str, mode: GameMode):
        """Oyunu başlatır."""
        try:
            # Oyun durumunu ayarla
            self.game_status = GameStatus(
                mode=mode,
                state=GameState.WAITING,
                current_game=game,
                current_player="player1",
                score={"player1": 0, "player2": 0},
                moves=[],
                start_time=time.time()
            )
            
            # Oyun yöneticisini başlat
            self.managers["game"].start_game(game, mode)
            
        except Exception as e:
            logging.error(f"Oyun başlatma hatası: {str(e)}")
            self.show_error(str(e))

    def show_error(self, message: str):
        """Hata mesajı gösterir."""
        try:
            self.page.show_snack_bar(
                flet.SnackBar(
                    content=flet.Text(message),
                    bgcolor=self.theme["error"]
                )
            )
            
        except Exception as e:
            logging.error(f"Hata mesajı gösterme hatası: {str(e)}")

    def show_message(self, message: str):
        """Mesaj gösterir."""
        try:
            self.page.show_snack_bar(
                flet.SnackBar(
                    content=flet.Text(message),
                    bgcolor=self.theme["primary"]
                )
            )
            
        except Exception as e:
            logging.error(f"Mesaj gösterme hatası: {str(e)}")

def create_styled_button(text: str, on_click, color: str) -> flet.ElevatedButton:
    """Stil uygulanmış buton oluşturur."""
    return flet.ElevatedButton(
        text=text,
        on_click=on_click,
        bgcolor=color,
        color="white",
        width=200
    )

class StatisticsManager:
    def __init__(self, app):
        self.app = app
        self.stats = GameStatistics()
        self.logger = logging.getLogger("StatisticsManager")
        
    def initialize(self):
        """İstatistik yöneticisini başlatır."""
        try:
            self.logger.info("İstatistik yöneticisi başlatılıyor...")
            # İstatistik dosyasının varlığını kontrol et
            if not os.path.exists(self.stats.stats_file):
                self.stats._save_statistics()
            self.logger.info("İstatistik yöneticisi başarıyla başlatıldı.")
        except Exception as e:
            self.logger.error(f"İstatistik yöneticisi başlatma hatası: {str(e)}")
            raise

    def record_game_result(self, game_name: str, result: str, score: int, moves: int, move_time: float):
        """Oyun sonucunu kaydeder."""
        try:
            self.stats.record_game_result(game_name, result, score, moves, move_time)
            self.logger.info(f"Oyun sonucu kaydedildi: {game_name} - {result}")
        except Exception as e:
            self.logger.error(f"Oyun sonucu kaydetme hatası: {str(e)}")

    def show_statistics(self):
        """İstatistik sayfasını gösterir."""
        try:
            self.app.page.clean()
            
            # Başlık
            title = flet.Text(
                self.app.managers["localization"].get_text("statistics"),
                size=32,
                weight=flet.FontWeight.BOLD,
                color=self.app.theme["primary"]
            )
            
            # Performans raporunu al
            report = self.stats.generate_performance_report()
            
            # Her oyun için istatistik kartları
            stats_cards = []
            for game, stats in report["overall_stats"].items():
                card = flet.Card(
                    content=flet.Container(
                        content=flet.Column([
                            flet.Text(game, size=20, weight=flet.FontWeight.BOLD),
                            flet.Text(f"Toplam Oyun: {stats['total_games']}"),
                            flet.Text(f"Kazanma Oranı: {stats['win_rate']:.1f}%"),
                            flet.Text(f"En Yüksek Skor: {stats['high_score']}"),
                            flet.Text(f"Oyun Başına Ortalama Hamle: {stats['avg_moves_per_game']:.1f}"),
                            flet.Text(f"Ortalama Hamle Süresi: {stats['avg_move_time']:.2f} saniye"),
                        ]),
                        padding=20
                    ),
                    elevation=5
                )
                stats_cards.append(card)
            
            # Başarılar bölümü
            achievements = []
            if report["achievements"]:
                achievements = [
                    flet.Text("Başarılar", size=24, weight=flet.FontWeight.BOLD),
                    flet.Divider(),
                    *[flet.Text(f"✨ {achievement}") for achievement in report["achievements"].keys()]
                ]
            
            # Oyun önerileri
            suggestions = self.stats.get_game_suggestions()
            suggestion_texts = []
            if suggestions:
                suggestion_texts = [
                    flet.Text("Öneriler", size=24, weight=flet.FontWeight.BOLD),
                    flet.Divider(),
                    *[flet.Text(suggestion) for suggestion in suggestions]
                ]
            
            # Grafikleri oluştur
            self.stats.plot_performance_graphs()
            
            # Ana düzen
            self.app.page.add(
                flet.Column([
                    title,
                    flet.Divider(),
                    flet.Row(stats_cards, wrap=True),
                    flet.Divider(),
                    *achievements,
                    flet.Divider(),
                    *suggestion_texts,
                    flet.ElevatedButton(
                        text=self.app.managers["localization"].get_text("back"),
                        on_click=lambda _: self.app.show_main_menu()
                    )
                ])
            )
            self.app.page.update()
            
        except Exception as e:
            self.logger.error(f"İstatistik sayfası gösterme hatası: {str(e)}")
            self.app.show_error(str(e))

    def get_game_suggestions(self) -> List[str]:
        """Oyun önerilerini alır."""
        try:
            return self.stats.get_game_suggestions()
        except Exception as e:
            self.logger.error(f"Oyun önerisi alma hatası: {str(e)}")
            return []

    def check_achievements(self, game_name: str, result: str, score: int) -> List[str]:
        """Başarıları kontrol eder."""
        try:
            return self.stats.check_achievements(game_name, result, score)
        except Exception as e:
            self.logger.error(f"Başarı kontrolü hatası: {str(e)}")
            return []

def main():
    """Uygulamayı başlatır."""
    try:
        app = MultiGameApp()
        flet.app(target=app.main)
        
    except Exception as e:
        logging.error(f"Uygulama başlatma hatası: {str(e)}")

if __name__ == "__main__":
    main()