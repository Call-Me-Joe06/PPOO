import tkinter as tk
import re

def load_data(filename):
    """Parsuje dane z formatu podanego w zadaniu."""
    with open(filename, 'r') as f:
        content = f.read()
    
    # Wyciąganie liczb dla X i Y przy użyciu wyrażeń regularnych
    x_match = re.search(r"Zmienna: x\s*\[\[(.*?)\]\]", content, re.DOTALL)
    y_match = re.search(r"Zmienna: y\s*\[\[(.*?)\]\]", content, re.DOTALL)
    
    def clean_list(match):
        # Zamienia tekstowy blok liczb na listę floatów
        raw_text = match.group(1).replace('[', '').replace(']', '')
        return [float(n) for n in raw_text.split()]

    return clean_list(x_match), clean_list(y_match)

def calculate_regression(x, y):
    """Oblicza parametry y = ax + b bez zewnętrznych bibliotek."""
    n = len(x)
    mean_x = sum(x) / n
    mean_y = sum(y) / n
    
    numerator = sum((x[i] - mean_x) * (y[i] - mean_y) for i in range(n))
    denominator = sum((x[i] - mean_x)**2 for i in range(n))
    
    slope = numerator / denominator
    intercept = mean_y - slope * mean_x
    return slope, intercept

class ChartApp:
    def __init__(self, x, y, slope, intercept):
        self.root = tk.Tk()
        self.root.title("Regresja Liniowa - Tkinter")
        
        self.canvas_width = 800
        self.canvas_height = 600
        self.padding = 50
        
        self.canvas = tk.Canvas(self.root, width=self.canvas_width, height=self.canvas_height, bg="white")
        self.canvas.pack(padx=10, pady=10)
        
        self.x, self.y = x, y
        self.slope, self.intercept = slope, intercept
        
        self.draw_chart()
        self.root.mainloop()

    def transform(self, val_x, val_y):
        """Przeskalowuje dane matematyczne na współrzędne pikseli Canvasa."""
        # Zakresy danych
        min_x, max_x = min(self.x), max(self.x)
        min_y, max_y = min(self.y), max(self.y)
        
        # Marginesy dla widoczności (rozszerzenie zakresu o 10%)
        span_x = (max_x - min_x) * 1.1
        span_y = (max_y - min_y) * 1.1
        mid_x, mid_y = (max_x + min_x)/2, (max_y + min_y)/2

        # Skalowanie
        px = self.padding + (val_x - (mid_x - span_x/2)) / span_x * (self.canvas_width - 2 * self.padding)
        # Y w Canvas jest odwrócone (0 na górze), więc odejmujemy od wysokości
        py = self.canvas_height - (self.padding + (val_y - (mid_y - span_y/2)) / span_y * (self.canvas_height - 2 * self.padding))
        return px, py

    def draw_chart(self):
        # 1. Rysowanie osi
        orig_x, orig_y = self.transform(0, 0)
        self.canvas.create_line(self.padding, orig_y, self.canvas_width - self.padding, orig_y, fill="lightgray") # Oś X
        self.canvas.create_line(orig_x, self.padding, orig_x, self.canvas_height - self.padding, fill="lightgray") # Oś Y

        # 2. Rysowanie punktów
        for i in range(len(self.x)):
            px, py = self.transform(self.x[i], self.y[i])
            self.canvas.create_oval(px-3, py-3, px+3, py+3, fill="blue", outline="darkblue")

        # 3. Rysowanie linii regresji
        x_start, x_end = min(self.x), max(self.x)
        y_start = self.slope * x_start + self.intercept
        y_end = self.slope * x_end + self.intercept
        
        ps_x, ps_y = self.transform(x_start, y_start)
        pe_x, pe_y = self.transform(x_end, y_end)
        
        self.canvas.create_line(ps_x, ps_y, pe_x, pe_y, fill="red", width=3)
        
        # 4. Napisy
        self.canvas.create_text(self.canvas_width/2, 20, text=f"Model: y = {self.slope:.4f}x + {self.intercept:.4f}", font=("Arial", 12, "bold"))
        self.canvas.create_text(self.canvas_width - 100, self.canvas_height - 20, text="Zmienna X", fill="gray")
        self.canvas.create_text(20, self.canvas_height/2, text="Zmienna Y", fill="gray", angle=90)
if __name__ == "__main__":
    try:
        data_x, data_y = load_data("DATA_LR.txt")
        a, b = calculate_regression(data_x, data_y)
        ChartApp(data_x, data_y, a, b)
    except FileNotFoundError:
        print("Błąd: Plik DATA_LR.txt nie istnieje!")