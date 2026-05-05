import tkinter as tk
from tkinter import ttk, scrolledtext
import numpy as np
import sys

# KONTROLA STARTU - to powinno pojawić się w czarnym oknie
print(">>> Inicjalizacja programu... Proszę czekać.")

class HeightAdjustmentApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Wyrównanie wysokości - Geodezja")
        self.root.geometry("750x650")

        # Styl GUI
        style = ttk.Style()
        style.configure("TButton", font=("Segoe UI", 10))
        style.configure("TLabel", font=("Segoe UI", 10))

        # --- GŁÓWNY KONTENER ---
        main_frame = ttk.Frame(root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- SEKCJA WEJŚCIOWA ---
        input_frame = ttk.LabelFrame(main_frame, text=" Parametry sieci (Dane z obrazka) ", padding="10")
        input_frame.pack(fill=tk.X, pady=5)

        # HR
        ttk.Label(input_frame, text="Wysokość punktu nawiązania HR [m]:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.ent_HR = ttk.Entry(input_frame, width=15)
        self.ent_HR.insert(0, "1.00")
        self.ent_HR.grid(row=0, column=1, padx=5, pady=2, sticky=tk.W)

        # Nagłówki
        ttk.Label(input_frame, text="Przewyższenie [m]", font=("Segoe UI", 9, "bold")).grid(row=1, column=1)
        ttk.Label(input_frame, text="Błąd m [cm]", font=("Segoe UI", 9, "bold")).grid(row=1, column=2)

        # Pola dla h1, h2, h3 i m1, m2, m3
        self.entries_h = []
        self.entries_m = []
        default_h = ["1.04", "2.05", "3.03"]
        default_m = ["2", "2", "4"]

        for i in range(3):
            ttk.Label(input_frame, text=f"Obserwacja h{i+1}:").grid(row=i+2, column=0, sticky=tk.W)
            
            ent_h = ttk.Entry(input_frame, width=15)
            ent_h.insert(0, default_h[i])
            ent_h.grid(row=i+2, column=1, padx=5, pady=2)
            self.entries_h.append(ent_h)

            ent_m = ttk.Entry(input_frame, width=15)
            ent_m.insert(0, default_m[i])
            ent_m.grid(row=i+2, column=2, padx=5, pady=2)
            self.entries_m.append(ent_m)

        # Przycisk
        self.btn_calc = ttk.Button(main_frame, text="WYKONAJ WYRÓWNANIE I ANALIZĘ", command=self.calculate)
        self.btn_calc.pack(fill=tk.X, pady=15)

        # --- SEKCJA WYNIKOWA ---
        output_frame = ttk.LabelFrame(main_frame, text=" Wyniki obliczeń MNK ", padding="10")
        output_frame.pack(fill=tk.BOTH, expand=True)

        self.txt_output = scrolledtext.ScrolledText(output_frame, font=("Consolas", 10), bg="#f8f9fa")
        self.txt_output.pack(fill=tk.BOTH, expand=True)

    def calculate(self):
        try:
            # 1. Pobieranie danych
            HR = float(self.ent_HR.get().replace(',', '.'))
            h = np.array([float(e.get().replace(',', '.')) for e in self.entries_h])
            m = np.array([float(e.get().replace(',', '.')) / 100.0 for e in self.entries_m])

            n, u = 3, 2

            # 2. Macierze (zgodnie z zadaniem)
            A = np.array([[1, 0], [-1, 1], [0, -1]])
            L = np.array([h[0], h[1], h[2] - HR])
            P = np.diag(1 / (m**2))

            # 3. Obliczenia podstawowe
            N = A.T @ P @ A
            n_vec = A.T @ P @ L
            N_inv = np.linalg.inv(N)
            x = N_inv @ n_vec
            HP1, HP2 = x

            # 4. Reszty i m0
            v = A @ x - L
            vPv = v @ P @ v
            m0_sq = vPv / (n - u)
            m0 = np.sqrt(m0_sq)

            # 5. Ocena dokładności wysokości
            Kxx = m0_sq * N_inv
            m_HP1 = np.sqrt(Kxx[0, 0])
            m_HP2 = np.sqrt(Kxx[1, 1])
            r_corr = Kxx[0, 1] / (m_HP1 * m_HP2)

            # 6. Ocena dokładności poprawek (Kvv)
            Qvv = np.linalg.inv(P) - A @ N_inv @ A.T
            Kvv = m0_sq * Qvv
            m_v = np.sqrt(np.diag(Kvv))

            # 7. Wyrównane przewyższenia i funkcje u
            h1w, h2w, h3w = HP1 - HR, HP2 - HP1, HR - HP2
            
            # u = H2 - H1
            F1 = np.array([-1, 1])
            m_u1 = np.sqrt(F1 @ Kxx @ F1.T)
            # u = h1 + h2 + h3
            m_u2 = 0 # Suma h_w jest zawsze zero w pętli zamkniętej
            # u = h1 - h2
            F3 = np.array([2, -1])
            m_u3 = np.sqrt(F3 @ Kxx @ F3.T)

            # RAPORT
            self.txt_output.delete(1.0, tk.END)
            out = []
            out.append("="*60)
            out.append(f"{'PARAMETR':<25} {'WARTOŚĆ [m]':<15} {'BŁĄD [mm]':<10}")
            out.append("-" * 60)
            out.append(f"{'Wysokość HP1:':<25} {HP1:12.4f} {m_HP1*1000:10.2f}")
            out.append(f"{'Wysokość HP2:':<25} {HP2:12.4f} {m_HP2*1000:10.2f}")
            out.append("-" * 60)
            out.append(f"Błąd m0 (typowy): {m0*1000:.2f} mm")
            out.append(f"Korelacja r(HP1, HP2): {r_corr:.4f}")
            out.append("-" * 60)
            out.append("POPRAWKI v [mm]:")
            for i in range(3):
                out.append(f" v{i+1}: {v[i]*1000:8.2f} (błąd m_v{i+1}: {m_v[i]*1000:.2f})")
            out.append("-" * 60)
            out.append("BŁĘDY ŚREDNIE FUNKCJI:")
            out.append(f" m(u = H2w - H1w):   {m_u1*1000:8.2f} mm")
            out.append(f" m(u = h1w + h2w + h3w): {m_u2*1000:8.2f} mm")
            out.append(f" m(u = h1w - h2w):   {m_u3*1000:8.2f} mm")
            out.append("="*60)
            
            self.txt_output.insert(tk.END, "\n".join(out))

        except Exception as e:
            self.txt_output.delete(1.0, tk.END)
            self.txt_output.insert(tk.END, f"BŁĄD DANYCH: {str(e)}")

# --- KLUCZOWA CZĘŚĆ URUCHAMIAJĄCA ---
if __name__ == "__main__":
    print(">>> Otwieranie okna GUI...")
    root = tk.Tk()
    app = HeightAdjustmentApp(root)
    root.mainloop()