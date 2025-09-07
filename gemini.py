import tkinter as tk
from tkinter import messagebox
import random

class NimGame:
    def __init__(self, master):
        self.master = master
        master.title("Nim Oyunu")

        self.heap_counts = [3, 5, 7]  # Başlangıçtaki taş yığınları
        self.heap_labels = []
        self.heap_buttons = []

        self.create_widgets()

    def create_widgets(self):
        # Taş yığınlarını gösteren etiketler ve butonlar
        for i, count in enumerate(self.heap_counts):
            frame = tk.Frame(self.master)
            frame.pack()

            label = tk.Label(frame, text=f"Yığın {i+1}: {count} taş")
            label.pack(side=tk.LEFT)
            self.heap_labels.append(label)

            buttons_frame = tk.Frame(frame)
            buttons_frame.pack(side=tk.LEFT)

            for j in range(1, 4): # Her yığından en fazla 3 taş alınabilir.
                button = tk.Button(buttons_frame, text=str(j),
                                   command=lambda i=i, j=j: self.take_stones(i, j), state=tk.NORMAL)
                button.pack(side=tk.LEFT)
                self.heap_buttons.append(button)


    def take_stones(self, heap_index, num_stones):
        if self.heap_counts[heap_index] >= num_stones:
            self.heap_counts[heap_index] -= num_stones
            self.update_labels()

            if self.game_over():
                self.disable_buttons()  # Oyun bittiğinde butonları devre dışı bırak
                if self.is_player_turn:
                    messagebox.showinfo("Oyun Bitti", "Kaybettiniz! Ceza: 10 şınav çekin!")
                else:
                    messagebox.showinfo("Oyun Bitti", "Kazandınız! Ödül: Kendinize bir kahve ısmarlayın!")
            else:
                self.computer_turn()

    def computer_turn(self):
        self.is_player_turn = False # Bilgisayarın sırası
        total_stones = sum(self.heap_counts)
        nim_sum = 0
        for count in self.heap_counts:
            nim_sum ^= count

        if nim_sum != 0:  # Optimal hamle varsa yap
            for i in range(len(self.heap_counts)):
                target_size = self.heap_counts[i] ^ nim_sum
                if target_size < self.heap_counts[i]:
                    take = self.heap_counts[i] - target_size
                    self.take_stones(i, take)
                    break # Hamle yapıldıktan sonra döngüyü kır
        else:  # Rastgele hamle yap
            non_empty_heaps = [i for i, count in enumerate(self.heap_counts) if count > 0]
            heap_index = random.choice(non_empty_heaps)
            take = random.randint(1, min(3, self.heap_counts[heap_index]))
            self.take_stones(heap_index, take)
        self.is_player_turn = True

    def update_labels(self):
        for i, count in enumerate(self.heap_counts):
            self.heap_labels[i].config(text=f"Yığın {i+1}: {count} taş")

        # Butonları güncelle - taş sayısından fazla buton varsa devre dışı bırak
        button_index = 0
        for i, count in enumerate(self.heap_counts):
            for j in range(1, 4):
                if count >= j:
                    self.heap_buttons[button_index].config(state=tk.NORMAL)
                else:
                    self.heap_buttons[button_index].config(state=tk.DISABLED)
                button_index += 1


    def game_over(self):
        return sum(self.heap_counts) == 0

    def disable_buttons(self):
        for button in self.heap_buttons:
            button.config(state=tk.DISABLED)

root = tk.Tk()
game = NimGame(root)
game.is_player_turn = True # Oyuncunun sırası ile başla
root.mainloop()