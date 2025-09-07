import flet as ft
from .constants import PRIMARY_COLOR, BUTTON_HOVER_COLOR

def create_styled_button(text, on_click, color=PRIMARY_COLOR, width=250, height=60, disabled=False):
    """Stilize edilmiş bir buton oluşturur"""
    return ft.ElevatedButton(
        text,
        width=width,
        height=height,
        bgcolor=color,
        color="white",
        on_click=on_click,
        disabled=disabled,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=15),
            elevation=5,
            animation_duration=300,
            padding=20,
            bgcolor={"hovered": BUTTON_HOVER_COLOR, "": color}
        )
    )

def create_game_header(title, mode):
    """Oyun başlığı ve mod bilgisini içeren header oluşturur"""
    return ft.Column(
        controls=[
            ft.Text(title, size=32, weight=ft.FontWeight.BOLD, color=PRIMARY_COLOR),
            ft.Text(
                "Çok Oyunculu Mod" if mode == "multiplayer" else "Tek Oyunculu Mod",
                size=16,
                color="green"
            )
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=5
    )

def create_game_info(current_player, is_server, player_score, opponent_score):
    """Oyun durumu bilgilerini içeren satır oluşturur"""
    return ft.Row(
        controls=[
            ft.Text(
                f"Sıra: {'Sizin' if (is_server and current_player == 1) or (not is_server and current_player == 2) else 'Rakip'} Turunda",
                size=20,
                color=PRIMARY_COLOR
            ),
            ft.Text(f"Skor: {player_score} - {opponent_score}", size=20, color=PRIMARY_COLOR)
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN
    )

def create_difficulty_selector(on_change):
    """Zorluk seviyesi seçici oluşturur"""
    return ft.Dropdown(
        label="Zorluk Seviyesi",
        width=200,
        options=[
            ft.dropdown.Option("Kolay"),
            ft.dropdown.Option("Orta"),
            ft.dropdown.Option("Zor")
        ],
        value="Orta",
        on_change=on_change
    )

def create_chat_box(on_send):
    """Sohbet kutusu oluşturur"""
    message_field = ft.TextField(
        label="Mesaj",
        width=300,
        multiline=True,
        min_lines=1,
        max_lines=3
    )
    
    send_button = create_styled_button(
        "Gönder",
        lambda e: on_send(e, message_field),
        width=100,
        height=40
    )
    
    return ft.Row(
        controls=[
            message_field,
            send_button
        ],
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=10
    )

def create_waiting_screen(message="Bekleniyor..."):
    """Bekleme ekranı oluşturur"""
    return ft.Column(
        controls=[
            ft.ProgressRing(width=50, height=50),
            ft.Text(message, size=20, color=PRIMARY_COLOR)
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=20
    )

def create_error_dialog(message, on_ok):
    """Hata diyaloğu oluşturur"""
    return ft.AlertDialog(
        title=ft.Text("Hata"),
        content=ft.Text(message),
        actions=[
            ft.TextButton("Tamam", on_click=on_ok)
        ]
    )

def create_confirmation_dialog(message, on_confirm, on_cancel):
    """Onay diyaloğu oluşturur"""
    return ft.AlertDialog(
        title=ft.Text("Onay"),
        content=ft.Text(message),
        actions=[
            ft.TextButton("Evet", on_click=on_confirm),
            ft.TextButton("Hayır", on_click=on_cancel)
        ]
    ) 