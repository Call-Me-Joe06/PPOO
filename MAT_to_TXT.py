import tkinter as tk
from tkinter import filedialog
from scipy.io import loadmat
import os

def wybierz_i_konwertuj():
    # Ukrywamy główne okno tkinter
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)  # Okno wyboru pojawi się na wierzchu

    # 1. Wybór pliku wejściowego .mat
    sciezka_mat = filedialog.askopenfilename(
        title="Wybierz plik MATLAB (.mat)",
        filetypes=[("Pliki MATLAB", "*.mat")]
    )

    if not sciezka_mat:
        print("Nie wybrano pliku. Zamykanie programu.")
        return

    # 2. Wybór miejsca zapisu pliku .txt
    # Domyślnie proponujemy tę samą nazwę, co plik wejściowy
    domyslna_nazwa = os.path.splitext(sciezka_mat)[0] + ".txt"
    sciezka_txt = filedialog.asksaveasfilename(
        title="Zapisz jako...",
        initialfile=os.path.basename(domyslna_nazwa),
        defaultextension=".txt",
        filetypes=[("Plik tekstowy", "*.txt")]
    )

    if not sciezka_txt:
        print("Anulowano zapis pliku.")
        return

    # 3. Odczyt i zapis danych
    try:
        data = loadmat(sciezka_mat)
        
        with open(sciezka_txt, 'w', encoding='utf-8') as f:
            for klucz, wartosc in data.items():
                if not klucz.startswith('__'):
                    f.write(f"Zmienna: {klucz}\n")
                    f.write(f"{wartosc}\n")
                    f.write("-" * 30 + "\n")
                    
        print(f"Sukces! Dane zostały zapisane w: {sciezka_txt}")
        
    except Exception as e:
        print(f"Wystąpił błąd podczas przetwarzania: {e}")

if __name__ == "__main__":
    wybierz_i_konwertuj()