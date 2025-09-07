import tkinter as tk
from tkinter import messagebox
import random

class NimGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Nim Oyunu")
        
        # Taş yığınları [Her bir yığındaki taş sayısını tutar]
        self.piles = [3, 5, 7]
        self.current_player = 1  # 1: Oyuncu 1, 2: Oyuncu 2
        
        # Arayüz Elemanları
        self.create_widgets()
    
    def create_widgets(self):
        self.title_label = tk.Label(self.root, text="Nim Oyunu", font=("Arial", 16, "bold"))
        self.title_label.pack(pady=10)

        # Taş yığınlarını göstermek için butonlar
        self.pile_buttons = []
        self.pile_labels = []
        
        for i, pile in enumerate(self.piles):
            frame = tk.Frame(self.root)
            frame.pack()

            label = tk.Label(frame, text=f"Yığın {i+1}: {pile} taş", font=("Arial", 12))
            label.pack(side="left", padx=10)
            self.pile_labels.append(label)
            
            button = tk.Button(frame, text=f"Taş Al ({i+1})", command=lambda idx=i: self.take_turn(idx))
            button.pack(side="right")
            self.pile_buttons.append(button)

        # Oyuncu sırası
        self.turn_label = tk.Label(self.root, text=f"Sıra: Oyuncu {self.current_player}", font=("Arial", 12))
        self.turn_label.pack(pady=10)

    def take_turn(self, pile_idx):
        if self.piles[pile_idx] == 0:
            messagebox.showwarning("Geçersiz Hamle", "Bu yığın zaten boş!")
            return
        
        # Oyuncu taş sayısını seçer
        stones = random.randint(1, self.piles[pile_idx])  # Oyuncu rastgele bir miktar taş alır
        self.piles[pile_idx] -= stones
        self.update_pile_labels()
        
        # Hamle bildirimi
        messagebox.showinfo("Hamle", f"Oyuncu {self.current_player}, Yığın {pile_idx+1}'den {stones} taş aldı.")
        
        # Oyunun bitip bitmediğini kontrol et
        if sum(self.piles) == 0:
            self.end_game()
        else:
            # Sırayı değiştir
            self.current_player = 2 if self.current_player == 1 else 1
            self.turn_label.config(text=f"Sıra: Oyuncu {self.current_player}")
    
    def update_pile_labels(self):
        for i, pile in enumerate(self.piles):
            self.pile_labels[i].config(text=f"Yığın {i+1}: {pile} taş")
    
    def end_game(self):
        loser = self.current_player  # Son taşı alan kaybeder
        winner = 2 if loser == 1 else 1
        
        # Ödül ve ceza mesajı
        messagebox.showinfo("Oyun Bitti", f"Oyuncu {loser} son taşı aldı!\nOyuncu {winner} KAZANDI!")
        if winner == 1:
            messagebox.showinfo("Ödül", "Oyuncu 1: Tebrikler! Harika bir strateji!")
        else:
            messagebox.showinfo("Ödül", "Oyuncu 2: Rakibini alt ettin!")
        
        # Oyunu yeniden başlatma
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    game = NimGame(root)
    root.mainloop()
