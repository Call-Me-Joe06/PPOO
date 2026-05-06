import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import numpy as np

class AdvancedHeightAdjustment:
    def __init__(self, root):
        self.root = root
        self.root.title("MNK - Zaawansowany Manager Sieci Niwelacyjnej")
        self.root.geometry("1100x850")

        # Dane strukturalne
        self.points = {} # { 'Nazwa': {'type': 'Stały'/'Szukany', 'val': wysokość} }
        self.observations = []

        self.setup_ui()
        
        # Domyślne dane na start
        self.add_point_to_list("HR", "Stały", "1.000")
        self.add_point_to_list("P1", "Szukany")
        self.add_point_to_list("P2", "Szukany")

    def setup_ui(self):
        # Główny podział: Lewo (Punkty) | Prawo (Obserwacje i Wyniki)
        self.paned_window = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        self.paned_window.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # --- PANEL LEWY: PUNKTY ---
        left_frame = ttk.LabelFrame(self.paned_window, text=" 1. Manager Punktów ", padding=10)
        self.paned_window.add(left_frame, weight=1)

        # Dodawanie punktu
        add_pt_frame = ttk.Frame(left_frame)
        add_pt_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(add_pt_frame, text="Nazwa:").grid(row=0, column=0)
        self.new_pt_name = ttk.Entry(add_pt_frame, width=8)
        self.new_pt_name.grid(row=0, column=1, padx=2)
        
        self.new_pt_type = ttk.Combobox(add_pt_frame, values=["Stały", "Szukany"], width=8, state="readonly")
        self.new_pt_type.set("Szukany")
        self.new_pt_type.grid(row=0, column=2, padx=2)

        ttk.Button(add_pt_frame, text="+", width=3, command=self.ui_add_point).grid(row=0, column=3)

        # Lista punktów (Scrollable)
        self.pt_list_canvas = tk.Canvas(left_frame, highlightthickness=0)
        self.pt_list_scroll = ttk.Scrollbar(left_frame, orient="vertical", command=self.pt_list_canvas.yview)
        self.pt_rows_frame = ttk.Frame(self.pt_list_canvas)
        
        self.pt_list_canvas.create_window((0, 0), window=self.pt_rows_frame, anchor="nw")
        self.pt_list_canvas.configure(yscrollcommand=self.pt_list_scroll.set)
        
        self.pt_list_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.pt_list_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.pt_rows_frame.bind("<Configure>", lambda e: self.pt_list_canvas.configure(scrollregion=self.pt_list_canvas.bbox("all")))

        # --- PANEL PRAWY: OBSERWACJE ---
        right_frame = ttk.Frame(self.paned_window, padding=10)
        self.paned_window.add(right_frame, weight=3)

        obs_lf = ttk.LabelFrame(right_frame, text=" 2. Obserwacje (Przewyższenia) ", padding=10)
        obs_lf.pack(fill=tk.BOTH, expand=True)

        # Nagłówki tabeli obs
        h_frame = ttk.Frame(obs_lf)
        h_frame.pack(fill=tk.X)
        for i, text in enumerate(["Od punktu", "Do punktu", "h [m]", "m [cm]", "Akcja"]):
            ttk.Label(h_frame, text=text, font=("Segoe UI", 9, "bold"), width=15 if i<2 else 10).grid(row=0, column=i, padx=5)

        self.obs_rows_container = ttk.Frame(obs_lf)
        self.obs_rows_container.pack(fill=tk.BOTH, expand=True)

        ttk.Button(right_frame, text="+ Dodaj obserwację", command=self.add_observation_row).pack(pady=5)
        ttk.Button(right_frame, text="WYKONAJ WYRÓWNANIE", command=self.calculate, style="Accent.TButton").pack(fill=tk.X, pady=5)

        self.txt_out = scrolledtext.ScrolledText(right_frame, height=15, font=("Consolas", 10))
        self.txt_out.pack(fill=tk.BOTH, expand=True)

    # --- LOGIKA PUNKTÓW ---
    def ui_add_point(self):
        name = self.new_pt_name.get().strip()
        pt_type = self.new_pt_type.get()
        if name and name not in self.points:
            self.add_point_to_list(name, pt_type)
            self.new_pt_name.delete(0, tk.END)
        else:
            messagebox.showwarning("Błąd", "Nazwa punktu musi być unikalna i niepusta!")

    def add_point_to_list(self, name, pt_type, default_val="0.000"):
        row = ttk.Frame(self.pt_rows_frame)
        row.pack(fill=tk.X, pady=2)

        lbl_name = ttk.Label(row, text=name, width=10, font=("Segoe UI", 9, "bold"))
        lbl_name.pack(side=tk.LEFT)

        lbl_type = ttk.Label(row, text=pt_type, width=8, foreground="blue" if pt_type=="Stały" else "green")
        lbl_type.pack(side=tk.LEFT)

        ent_val = ttk.Entry(row, width=10)
        if pt_type == "Stały":
            ent_val.insert(0, default_val)
        else:
            ent_val.insert(0, "---")
            ent_val.config(state="disabled")
        ent_val.pack(side=tk.LEFT, padx=5)

        btn_del = ttk.Button(row, text="X", width=3, command=lambda: self.remove_point(name, row))
        btn_del.pack(side=tk.LEFT)

        self.points[name] = {'type': pt_type, 'entry': ent_val, 'frame': row}

    def remove_point(self, name, frame):
        frame.destroy()
        del self.points[name]

    # --- LOGIKA OBSERWACJI ---
    def add_observation_row(self):
        row_id = len(self.observations)
        row_frame = ttk.Frame(self.obs_rows_container)
        row_frame.pack(fill=tk.X, pady=2)

        # Comboboxy z postcommand - zawsze aktualna lista punktów
        cb_from = ttk.Combobox(row_frame, width=15, state="readonly")
        cb_to = ttk.Combobox(row_frame, width=15, state="readonly")
        
        cb_from.config(postcommand=lambda: self.refresh_combos(cb_from))
        cb_to.config(postcommand=lambda: self.refresh_combos(cb_to))

        cb_from.grid(row=0, column=0, padx=5)
        cb_to.grid(row=0, column=1, padx=5)

        ent_h = ttk.Entry(row_frame, width=10)
        ent_h.insert(0, "0.000")
        ent_h.grid(row=0, column=2, padx=5)

        ent_m = ttk.Entry(row_frame, width=10)
        ent_m.insert(0, "2.0")
        ent_m.grid(row=0, column=3, padx=5)

        btn_del = ttk.Button(row_frame, text="Usuń", width=6, command=lambda: self.remove_obs(row_id, row_frame))
        btn_del.grid(row=0, column=4, padx=5)

        self.observations.append({
            'frame': row_frame, 'from': cb_from, 'to': cb_to, 'h': ent_h, 'm': ent_m
        })

    def refresh_combos(self, combo):
        combo['values'] = sorted(list(self.points.keys()))

    def remove_obs(self, r_id, frame):
        frame.destroy()
        self.observations = [o for o in self.observations if o['frame'] != frame]

    # --- OBLICZENIA MNK ---
    def calculate(self):
        try:
            # 1. Identyfikacja niewiadomych
            unknown_names = [name for name, d in self.points.items() if d['type'] == "Szukany"]
            u = len(unknown_names)
            n = len(self.observations)
            f = n - u

            if u == 0: raise ValueError("Dodaj przynajmniej jeden punkt szukany!")
            if f < 0: raise ValueError(f"Brak nadmiarowości! (Obs: {n}, Niewiadome: {u})")

            # Mapowanie indeksów dla macierzy A
            u_map = {name: i for i, name in enumerate(unknown_names)}

            A = np.zeros((n, u))
            L = np.zeros(n)
            P_diag = []

            for i, obs in enumerate(self.observations):
                p1, p2 = obs['from'].get(), obs['to'].get()
                h = float(obs['h'].get().replace(',', '.'))
                m = float(obs['m'].get().replace(',', '.')) / 100.0
                
                if not p1 or not p2: raise ValueError(f"Wiersz {i+1}: Wybierz oba punkty!")

                # h = H_to - H_from
                rhs = h
                # Punkt końcowy (To)
                if self.points[p2]['type'] == "Szukany":
                    A[i, u_map[p2]] = 1
                else:
                    rhs += float(self.points[p2]['entry'].get().replace(',', '.'))

                # Punkt początkowy (From)
                if self.points[p1]['type'] == "Szukany":
                    A[i, u_map[p1]] = -1
                else:
                    rhs -= float(self.points[p1]['entry'].get().replace(',', '.'))
                
                L[i] = rhs
                P_diag.append(1.0 / (m**2))

            # Macierze
            P = np.diag(P_diag)
            N = A.T @ P @ A
            n_vec = A.T @ P @ L
            
            x = np.linalg.solve(N, n_vec)
            v = A @ x - L
            vPv = v @ P @ v
            m0 = np.sqrt(vPv / f) if f > 0 else 0
            
            # Raport
            self.txt_out.delete(1.0, tk.END)
            res = [f"{'WYNIKI WYRÓWNANIA MNK':^50}", "="*50]
            res.append(f"Punkty szukane (u): {u} | Obserwacje (n): {n} | f: {f}")
            res.append("-" * 50)
            for name, idx in u_map.items():
                res.append(f"Punkt {name:8} : {x[idx]:10.4f} m")
            res.append("-" * 50)
            res.append(f"Błąd m0: {m0*1000:.2f} mm")
            res.append(f"Suma [pvv]: {vPv:.6f}")
            
            self.txt_out.insert(tk.END, "\n".join(res))

        except Exception as e:
            messagebox.showerror("Błąd obliczeń", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = AdvancedHeightAdjustment(root)
    root.mainloop()