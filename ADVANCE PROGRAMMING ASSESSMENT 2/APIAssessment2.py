import tkinter as tk
from tkinter import messagebox
import requests
from PIL import Image, ImageTk
from io import BytesIO

class PokemonAPI:
    def __init__(self):
        # Sets up the base URLs for PokeAPI endpoints
        self.base_url = "https://pokeapi.co/api/v2/pokemon/"
        self.species_url = "https://pokeapi.co/api/v2/pokemon-species/"

    def fetch_pokemon_data(self, identifier):
        # Fetches core stats and data for a specific Pokemon
        try:
            response = requests.get(f"{self.base_url}{identifier.lower()}")
            if response.status_code == 200:
                return response.json()
            return None
        except requests.exceptions.RequestException:
            return None

    def fetch_species_data(self, identifier):
        # Fetches species info to check for Legendary/Mythical status
        try:
            response = requests.get(f"{self.species_url}{identifier.lower()}")
            if response.status_code == 200:
                return response.json()
            return {}
        except Exception:
            return {}

    def get_rank_info(self, data, species_data):
        # Determines rank based on Legendary status and total stats
        if species_data.get('is_legendary') or species_data.get('is_mythical'):
            return "LEGENDARY"
        
        bst = sum([s['base_stat'] for s in data['stats']])
        if bst >= 500: return "RARE"
        elif bst >= 350: return "UNCOMMON"
        else: return "COMMON"

    def fetch_image(self, url):
        # Downloads the Pokemon sprite image from the API
        try:
            response = requests.get(url)
            if response.status_code == 200:
                return Image.open(BytesIO(response.content))
            return None
        except Exception:
            return None

class PokedexApp:
    def __init__(self, root):
        # Initializes the main window, theme, and API object
        self.root = root
        self.root.title("RENZ POKEDEX v3.0")
        self.root.geometry("750x650")
        
        self.theme = {
            "bg": "#000000",
            "primary": "#4B0082",
            "accent": "#00D4FF",
            "text": "#FFFFFF",
            "panel": "#1A1A1A"
        }
        
        self.rank_styles = {
            "COMMON": {"bg": "#4A4A4A", "fg": "#FFFFFF", "border": "#808080"},
            "UNCOMMON": {"bg": "#1E5631", "fg": "#FFFFFF", "border": "#2ECC71"},
            "RARE": {"bg": "#1A3A5F", "fg": "#FFFFFF", "border": "#3498DB"},
            "LEGENDARY": {"bg": "#B8860B", "fg": "#000000", "border": "#FFD700"}
        }
        
        self.root.configure(bg=self.theme["bg"])
        self.api = PokemonAPI()
        self.current_image = None 

        self.setup_ui()

    def setup_ui(self):
        # Creates the GUI layout including header, search, and monitor
        header_container = tk.Frame(self.root, bg=self.theme["accent"], padx=2, pady=2)
        header_container.pack(pady=15)
        
        header_inner = tk.Frame(header_container, bg=self.theme["bg"], padx=30, pady=10)
        header_inner.pack()
        
        tk.Label(
            header_inner, 
            text="RENZ POKEDEX", 
            font=("Fixedsys", 36, "bold"), 
            bg=self.theme["bg"], 
            fg=self.theme["accent"]
        ).pack()

        search_frame = tk.Frame(self.root, bg=self.theme["bg"])
        search_frame.pack(pady=10)

        self.search_entry = tk.Entry(
            search_frame, 
            font=("Courier", 16), 
            width=20, 
            bg=self.theme["panel"],
            fg=self.theme["text"],
            insertbackground="white",
            bd=0,
            highlightthickness=2,
            highlightbackground=self.theme["primary"]
        )
        self.search_entry.grid(row=0, column=0, padx=10)
        self.search_entry.bind('<Return>', lambda event: self.handle_search())

        tk.Button(
            search_frame, 
            text="SCAN", 
            command=self.handle_search, 
            font=("Impact", 12),
            bg=self.theme["accent"], 
            fg=self.theme["bg"],
            width=10,
            relief="flat"
        ).grid(row=0, column=1)

        self.screen_border = tk.Frame(self.root, bg=self.theme["primary"], padx=4, pady=4)
        self.screen_border.pack(pady=10, padx=40, fill="both", expand=True)

        self.screen_frame = tk.Frame(self.screen_border, bg="#121212")
        self.screen_frame.pack(fill="both", expand=True)

        self.rank_label = tk.Label(
            self.screen_frame, 
            text="[ SYSTEM IDLE ]", 
            font=("Courier", 14, "bold"),
            bg="#121212",
            fg=self.theme["accent"]
        )
        self.rank_label.pack(pady=10)

        self.data_container = tk.Frame(self.screen_frame, bg="#121212")
        self.data_container.pack(fill="both", expand=True, padx=20)

        self.display_area = tk.Text(
            self.data_container, 
            height=12, 
            width=30, 
            font=("Courier", 11, "bold"), 
            state='disabled', 
            bg="#121212", 
            fg="white",
            bd=0
        )
        self.display_area.pack(side="left", padx=10, pady=10)

        self.image_label = tk.Label(self.data_container, bg="#121212")
        self.image_label.pack(side="right", padx=20, pady=10)

        control_frame = tk.Frame(self.root, bg=self.theme["bg"])
        control_frame.pack(side="bottom", pady=20)

        self.clear_button = tk.Button(
            control_frame, 
            text="CLEAR SCREEN", 
            command=self.clear_display,
            font=("Courier", 10, "bold"),
            bg="#555555",
            fg="white",
            width=18,
            relief="flat"
        )
        self.clear_button.grid(row=0, column=0, padx=10)

        self.reboot_button = tk.Button(
            control_frame, 
            text="REBOOT SYSTEM", 
            command=self.reboot_system,
            font=("Courier", 10, "bold"),
            bg=self.theme["primary"],
            fg="white",
            width=18,
            relief="flat"
        )
        self.reboot_button.grid(row=0, column=1, padx=10)

    def handle_search(self):
        # Triggers the data fetching process when the user clicks SCAN
        query = self.search_entry.get().strip()
        if not query: return

        data = self.api.fetch_pokemon_data(query)
        species = self.api.fetch_species_data(query)
        
        if data:
            rank = self.api.get_rank_info(data, species)
            img_url = data['sprites']['front_default']
            pil_img = self.api.fetch_image(img_url)
            self.update_ui(data, pil_img, rank)
        else:
            messagebox.showerror("SCAN ERROR", "Target not found.")

    def update_ui(self, data, pil_img, rank):
        # Updates the screen with stats, image, and colors based on rank
        style = self.rank_styles[rank]
        
        self.screen_frame.config(bg=style["bg"])
        self.screen_border.config(bg=style["border"])
        self.data_container.config(bg=style["bg"])
        self.image_label.config(bg=style["bg"])
        self.display_area.config(bg=style["bg"], fg=style["fg"])
        
        rank_text = f"--- {rank} TARGET ---" if rank != "LEGENDARY" else f"★ {rank} DETECTED ★"
        self.rank_label.config(text=rank_text, bg=style["bg"], fg=style["fg"])

        if pil_img:
            pil_img = pil_img.resize((220, 220), Image.NEAREST)
            self.current_image = ImageTk.PhotoImage(pil_img)
            self.image_label.config(image=self.current_image)

        self.display_area.config(state='normal')
        self.display_area.delete('1.0', tk.END)

        bst = sum([s['base_stat'] for s in data['stats']])
        info = f"NAME: {data['name'].upper()}\n"
        info += f"INDEX: #{str(data['id']).zfill(3)}\n"
        info += f"BST  : {bst}\n"
        info += "=" * 20 + "\n"
        for s in data['stats']:
            name = s['stat']['name'].replace('-', ' ').upper()
            info += f"{name.ljust(12)}: {s['base_stat']}\n"

        self.display_area.insert(tk.END, info)
        self.display_area.config(state='disabled')

    def clear_display(self):
        # Resets all display fields and colors to the default idle state
        self.search_entry.delete(0, tk.END)
        self.image_label.config(image='')
        self.current_image = None
        self.screen_frame.config(bg="#121212")
        self.screen_border.config(bg=self.theme["primary"])
        self.data_container.config(bg="#121212")
        self.image_label.config(bg="#121212")
        self.display_area.config(bg="#121212", state='normal')
        self.display_area.delete('1.0', tk.END)
        self.display_area.config(state='disabled')
        self.rank_label.config(bg="#121212", text="[ SYSTEM IDLE ]", fg=self.theme["accent"])

    def reboot_system(self):
        # Fully resets the system and displays a confirmation message
        self.clear_display()
        messagebox.showinfo("SYSTEM", "RENZ POKEDEX successfully rebooted.")

if __name__ == "__main__":
    # Entry point to start the Tkinter application loop
    root = tk.Tk()
    app = PokedexApp(root)
    root.mainloop()
