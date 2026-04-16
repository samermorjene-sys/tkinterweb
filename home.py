import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageDraw
import connexion as db   # Connexion à la base de données


class Home:
    def __init__(self, root, username="Admin", role="admin"):
        self.root = root
        self.root.title("ShAHID — Accueil")
        self.root.geometry("1100x750")
        self.root.resizable(True, True)
        self.root.minsize(1100, 750)

        # ─── Couleurs ─────────────────────────────────
        self.ACCENT      = "#E50914"
        self.HOVER_BTN   = "#ff1f2b"
        self.TEXT        = "#ffffff"
        self.SUBTEXT     = "#bbbbbb"
        self.CARD_BG     = "#1a1a2e"
        self.CARD_BORDER = "#2a2a4e"
        self.SIDEBAR_BG  = "#12121f"
        self.MAIN_BG     = "#0f0f1a"
        self.STAT_BG     = "#16213e"

        self.username    = username
        self.role        = role
        self.active_page = "accueil"

        # ─── Chargement des films depuis la BDD ─────────────────────────────
        self.tous_les_films = db.get_all_films()
        
        # Fallback si la base est vide
        if not self.tous_les_films:
            self.tous_les_films = [
                {"id": 1, "titre": "Gladiator", "genre": "Action", "annee": 2000, "note": "⭐ 8.5",
                 "synopsis": "Un général romain trahi devient gladiateur.", "image": r"images\gladiator.jpg", "nouveaute": 0},
                {"id": 2, "titre": "The Dark Knight", "genre": "Thriller", "annee": 2008, "note": "⭐ 9.0",
                 "synopsis": "Batman affronte le Joker.", "image": r"images\darkknight.jpg", "nouveaute": 0},
                {"id": 3, "titre": "Oppenheimer", "genre": "Drame", "annee": 2023, "note": "⭐ 8.5",
                 "synopsis": "L'histoire du créateur de la bombe atomique.", "image": r"images\oppenheimer.jpg", "nouveaute": 1},
            ]

        self.films_nouveautes = [f for f in self.tous_les_films if f.get("nouveaute") == 1]
        self.films_hero       = self.films_nouveautes.copy() if self.films_nouveautes else self.tous_les_films[:5]

        # ─── Données genres avec images ───────────────
        self.genres_data = [
            {"nom": "Action",   "image": r"images\genre_action.jpg"},
            {"nom": "Sci-Fi",   "image": r"images\genre_scifi.jpg"},
            {"nom": "Drame",    "image": r"images\genre_drame.jpg"},
            {"nom": "Thriller", "image": r"images\genre_thriller.jpg"},
            {"nom": "Horreur",  "image": r"images\genre_horreur.jpg"},
            {"nom": "Romance",  "image": r"images\genre_romance.jpg"},
            {"nom": "Comédie",  "image": r"images\genre_comedie.jpg"},
            {"nom": "Fantasy",  "image": r"images\genre_fantasy.jpg"},
        ]

        self.genres = ["Tous", "Action", "Sci-Fi", "Drame", "Thriller", "Horreur", 
                       "Romance", "Comédie", "Fantasy", "Animation"]
        self.annees = ["Toutes", "2026", "2025", "2024", "2023", "2022", "2021", "2020", "Avant 2020"]

        self.hero_index  = 0
        self.hero_photos = {}
        self.hero_job    = None
        self.genre_photos = []

        self._build_ui()

    # ═══════════════════════════════════════════════════════════════════════
    #  BUILD UI
    # ═══════════════════════════════════════════════════════════════════════
    def _build_ui(self):
        self.root.configure(bg=self.MAIN_BG)
        self._build_hero()
        self._build_navbar()
        self.bottom = tk.Frame(self.root, bg=self.MAIN_BG)
        self.bottom.pack(fill="both", expand=True)
        self._build_sidebar()
        self._build_main()

    # ═══════════════════════════════════════════════════════════════════════
    #  HERO SECTION
    # ═══════════════════════════════════════════════════════════════════════
    def _build_hero(self):
        self.hero_frame = tk.Frame(self.root, bg=self.MAIN_BG, height=220)
        self.hero_frame.pack(fill="x")
        self.hero_frame.pack_propagate(False)

        self.hero_canvas = tk.Canvas(self.hero_frame, height=220, highlightthickness=0, bg=self.MAIN_BG)
        self.hero_canvas.pack(fill="both", expand=True)

        self.hero_titre = self.hero_canvas.create_text(80, 90, anchor="w", text="", 
                                                       font=("Georgia", 26, "bold"), fill=self.TEXT)
        self.hero_genre = self.hero_canvas.create_text(80, 130, anchor="w", text="", 
                                                       font=("Helvetica", 12), fill=self.ACCENT)
        self.hero_synopsis = self.hero_canvas.create_text(80, 158, anchor="w", text="", 
                                                          font=("Helvetica", 11), fill=self.SUBTEXT, width=600)
        self.hero_note = self.hero_canvas.create_text(80, 190, anchor="w", text="", 
                                                      font=("Helvetica", 12, "bold"), fill="#f39c12")
        self._update_hero()

    def _make_hero_bg(self, film):
        img = Image.new("RGB", (1100, 220))
        draw = ImageDraw.Draw(img)
        colors = [(20,0,10),(10,0,30),(30,10,0),(0,10,30),(20,10,0),(0,20,20),(25,5,5)]
        idx = 0
        if self.films_hero:
            idx = self.films_hero.index(film) % len(colors)
        c = colors[idx]
        for y in range(220):
            r = int(c[0] + 30 * y / 220)
            g = int(c[1] + 20 * y / 220)
            b = int(c[2] + 40 * y / 220)
            draw.line([(0, y), (1100, y)], fill=(r, g, b))
        overlay = Image.new("RGBA", (1100, 220), (0, 0, 0, 80))
        return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

    def _update_hero(self):
        if not self.films_hero:
            return
        film = self.films_hero[self.hero_index]
        try:
            img = Image.open(film["image"])
            img = img.resize((1100, 220), Image.LANCZOS)
            overlay = Image.new("RGBA", img.size, (0, 0, 0, 150))
            img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
        except Exception:
            img = self._make_hero_bg(film)

        photo = ImageTk.PhotoImage(img)
        self.hero_photos["bg"] = photo
        self.hero_canvas.delete("bg")
        self.hero_canvas.create_image(0, 0, anchor="nw", image=photo, tags="bg")
        self.hero_canvas.tag_lower("bg")

        self.hero_canvas.itemconfig(self.hero_titre,    text=film["titre"])
        self.hero_canvas.itemconfig(self.hero_genre,    text=f"  {film.get('genre', '')}  •  {film.get('annee', '')}")
        self.hero_canvas.itemconfig(self.hero_synopsis, text=film.get("synopsis", ""))
        self.hero_canvas.itemconfig(self.hero_note,     text=film.get("note", ""))

        self._update_hero_dots()

        if self.hero_job:
            self.root.after_cancel(self.hero_job)
        self.hero_job = self.root.after(4000, self._next_hero)

    def _next_hero(self):
        self.hero_index = (self.hero_index + 1) % len(self.films_hero)
        self._update_hero()

    def _go_hero(self, idx):
        self.hero_index = idx
        self._update_hero()

    def _update_hero_dots(self):
        self.hero_canvas.delete("dots")
        total = len(self.films_hero)
        if total == 0: return
        start_x = 1100 // 2 - (total * 18) // 2
        for i in range(total):
            x = start_x + i * 18
            color = self.ACCENT if i == self.hero_index else self.SUBTEXT
            radius = 5 if i == self.hero_index else 3
            dot = self.hero_canvas.create_oval(x-radius, 210-radius, x+radius, 210+radius,
                                               fill=color, outline="", tags="dots")
            self.hero_canvas.tag_bind(dot, "<Button-1>", lambda e, idx=i: self._go_hero(idx))

    # ═══════════════════════════════════════════════════════════════════════
    #  NAVBAR
    # ═══════════════════════════════════════════════════════════════════════
    def _build_navbar(self):
        navbar = tk.Frame(self.root, bg=self.CARD_BG, height=50,
                          highlightbackground=self.CARD_BORDER, highlightthickness=1)
        navbar.pack(fill="x")
        navbar.pack_propagate(False)

        tk.Label(navbar, text="ShAHID", font=("Georgia", 18, "bold"),
                 bg=self.CARD_BG, fg=self.ACCENT).pack(side="left", padx=20)

        if self.role == "admin":
            btn_add = tk.Button(navbar, text="➕ Ajouter Film", font=("Helvetica", 10, "bold"),
                                bg=self.ACCENT, fg=self.TEXT, relief="flat", bd=0, cursor="hand2",
                                command=self._add_film)
            btn_add.pack(side="right", padx=10)
            btn_add.bind("<Enter>", lambda e: btn_add.config(bg=self.HOVER_BTN))
            btn_add.bind("<Leave>", lambda e: btn_add.config(bg=self.ACCENT))

        btn_out = tk.Button(navbar, text="🚪 Déconnexion", font=("Helvetica", 10),
                            bg=self.CARD_BG, fg=self.SUBTEXT, relief="flat", bd=0, cursor="hand2",
                            command=self._logout)
        btn_out.pack(side="right", padx=20)
        btn_out.bind("<Enter>", lambda e: btn_out.config(fg=self.ACCENT))
        btn_out.bind("<Leave>", lambda e: btn_out.config(fg=self.SUBTEXT))

        tk.Label(navbar, text=f"👤 {self.username}  |  {self.role.upper()}",
                 font=("Helvetica", 10), bg=self.CARD_BG, fg=self.SUBTEXT).pack(side="right", padx=10)

    # ═══════════════════════════════════════════════════════════════════════
    #  SIDEBAR
    # ═══════════════════════════════════════════════════════════════════════
    def _build_sidebar(self):
        sidebar = tk.Frame(self.bottom, bg=self.SIDEBAR_BG, width=190,
                           highlightbackground=self.CARD_BORDER, highlightthickness=1)
        sidebar.pack(fill="y", side="left")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="MENU", font=("Helvetica", 9, "bold"),
                 bg=self.SIDEBAR_BG, fg=self.SUBTEXT).pack(pady=(20, 5), padx=20, anchor="w")
        tk.Frame(sidebar, height=1, bg=self.CARD_BORDER).pack(fill="x", padx=15, pady=5)

        self.sidebar_buttons = {}
        items = [("🏠  Accueil", "accueil"), ("🎬  Films", "films"), ("👤  Acteurs", "acteurs")]

        for label, page in items:
            btn = tk.Button(sidebar, text=label, font=("Helvetica", 11),
                            bg=self.SIDEBAR_BG, fg=self.TEXT,
                            activebackground=self.CARD_BG, activeforeground=self.ACCENT,
                            relief="flat", bd=0, cursor="hand2", anchor="w", padx=20,
                            command=lambda p=page: self._navigate(p))
            btn.pack(fill="x", pady=2)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=self.CARD_BG, fg=self.ACCENT))
            btn.bind("<Leave>", lambda e, b=btn, p=page: b.config(
                bg=self.CARD_BG if p == self.active_page else self.SIDEBAR_BG,
                fg=self.ACCENT if p == self.active_page else self.TEXT))
            self.sidebar_buttons[page] = btn

        self._set_active_btn("accueil")

    def _build_main(self):
        self.main_frame = tk.Frame(self.bottom, bg=self.MAIN_BG)
        self.main_frame.pack(fill="both", expand=True)
        self._show_accueil()

    # ═══════════════════════════════════════════════════════════════════════
    #  PAGE ACCUEIL + GENRES + NOUVEAUTÉS + RECHERCHE
    # ═══════════════════════════════════════════════════════════════════════
    def _show_accueil(self):
        self._clear_main()
        canvas = tk.Canvas(self.main_frame, bg=self.MAIN_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.main_frame, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        content = tk.Frame(canvas, bg=self.MAIN_BG)
        cw = canvas.create_window((0, 0), window=content, anchor="nw")

        canvas.bind("<Configure>", lambda e: canvas.itemconfig(cw, width=e.width))
        content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

        self._build_search_bar(content)
        self._build_genres_section(content)
        self._build_nouveautes_section(content, self.films_nouveautes)

    def _build_genres_section(self, parent):
        tk.Label(parent, text="🎭  Parcourir par Genre", font=("Helvetica", 15, "bold"),
                 bg=self.MAIN_BG, fg=self.TEXT).pack(anchor="w", padx=25, pady=(20, 10))
        tk.Frame(parent, height=2, bg=self.ACCENT).pack(fill="x", padx=25, pady=(0, 15))

        grid = tk.Frame(parent, bg=self.MAIN_BG)
        grid.pack(fill="x", padx=20, pady=(0, 20))
        for c in range(4):
            grid.columnconfigure(c, weight=1, uniform="genre_col")

        self.genre_photos = []
        for i, genre in enumerate(self.genres_data):
            col = i % 4
            row = i // 4
            self._build_genre_card(grid, genre, row, col)

    def _build_genre_card(self, parent, genre, row, col):
        card_canvas = tk.Canvas(parent, height=140, highlightbackground=self.CARD_BORDER,
                                highlightthickness=1, cursor="hand2")
        card_canvas.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

        try:
            img = Image.open(genre["image"])
        except Exception:
            img = self._make_genre_bg(genre["nom"])

        img = img.resize((280, 140), Image.LANCZOS)
        overlay = Image.new("RGBA", img.size, (0, 0, 0, 140))
        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

        photo = ImageTk.PhotoImage(img)
        self.genre_photos.append(photo)

        card_canvas.create_image(0, 0, anchor="nw", image=photo)
        card_canvas.create_text(140, 60, text=genre["nom"], font=("Georgia", 16, "bold"),
                                fill=self.TEXT, anchor="center")
        nb = sum(1 for f in self.tous_les_films if f["genre"] == genre["nom"])
        card_canvas.create_text(140, 90, text=f"{nb} film{'s' if nb > 1 else ''}",
                                font=("Helvetica", 10), fill=self.SUBTEXT, anchor="center")

        card_canvas.bind("<Enter>", lambda e: card_canvas.config(highlightbackground=self.ACCENT))
        card_canvas.bind("<Leave>", lambda e: card_canvas.config(highlightbackground=self.CARD_BORDER))
        card_canvas.bind("<Button-1>", lambda e, g=genre["nom"]: self._filter_by_genre(g))

    def _make_genre_bg(self, nom):
        couleurs = {"Action":(80,10,10), "Sci-Fi":(10,20,80), "Drame":(20,40,20),
                    "Thriller":(40,10,40), "Horreur":(10,10,10), "Romance":(80,20,40),
                    "Comédie":(80,60,10), "Fantasy":(30,10,80)}
        c = couleurs.get(nom, (30,30,30))
        img = Image.new("RGB", (280, 140))
        draw = ImageDraw.Draw(img)
        for y in range(140):
            r = min(255, int(c[0] + 60 * y / 140))
            g = min(255, int(c[1] + 40 * y / 140))
            b = min(255, int(c[2] + 60 * y / 140))
            draw.line([(0, y), (280, y)], fill=(r, g, b))
        return img

    def _filter_by_genre(self, genre_nom):
        result = [f for f in self.tous_les_films if f["genre"] == genre_nom]
        self._show_accueil_filtered(result, titre=f"🎭  {genre_nom}")

    def _build_nouveautes_section(self, parent, films):
        tk.Label(parent, text="🆕  Nouveautés", font=("Helvetica", 15, "bold"),
                 bg=self.MAIN_BG, fg=self.TEXT).pack(anchor="w", padx=25, pady=(20, 10))
        tk.Frame(parent, height=2, bg=self.ACCENT).pack(fill="x", padx=25, pady=(0, 15))

        if not films:
            tk.Label(parent, text="Aucune nouveauté.", bg=self.MAIN_BG, fg=self.SUBTEXT).pack(padx=25, pady=10)
            return

        grid = tk.Frame(parent, bg=self.MAIN_BG)
        grid.pack(fill="x", padx=20, pady=(0, 20))
        for c in range(4):
            grid.columnconfigure(c, weight=1, uniform="nouv_col")

        for i, film in enumerate(films):
            col = i % 4
            row = i // 4
            self._build_nouveaute_card(grid, film, row, col)

    def _build_nouveaute_card(self, parent, film, row, col):
        card = tk.Frame(parent, bg=self.CARD_BG, highlightbackground=self.CARD_BORDER,
                        highlightthickness=1, cursor="hand2")
        card.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

        img_frame = tk.Frame(card, bg=self.STAT_BG, height=220)
        img_frame.pack(fill="x")
        img_frame.pack_propagate(False)

        try:
            img = Image.open(film.get("image", ""))
            img = img.resize((280, 220), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            lbl = tk.Label(img_frame, image=photo, bg=self.STAT_BG)
            lbl.image = photo
            lbl.pack(fill="both", expand=True)
        except:
            self._placeholder_img(img_frame, film, size="large")

        if film.get("nouveaute"):
            tk.Label(img_frame, text=" 🆕 NOUVEAU ", font=("Helvetica", 8, "bold"),
                     bg=self.ACCENT, fg=self.TEXT).place(x=8, y=8)

        info = tk.Frame(card, bg=self.CARD_BG)
        info.pack(fill="both", expand=True, padx=10, pady=8)

        tk.Label(info, text=film["titre"], font=("Helvetica", 13, "bold"),
                 bg=self.CARD_BG, fg=self.TEXT, wraplength=240, anchor="w").pack(anchor="w")
        tk.Label(info, text=f"{film.get('genre')}  •  {film.get('annee')}", 
                 font=("Helvetica", 10), bg=self.CARD_BG, fg=self.SUBTEXT).pack(anchor="w", pady=(3,0))
        tk.Label(info, text=film.get("note"), font=("Helvetica", 11, "bold"),
                 bg=self.CARD_BG, fg="#f39c12").pack(anchor="w", pady=(4,0))

        synopsis_court = film.get("synopsis", "")[:80] + "..." if len(film.get("synopsis", "")) > 80 else film.get("synopsis", "")
        tk.Label(info, text=synopsis_court, font=("Helvetica", 9), bg=self.CARD_BG,
                 fg=self.SUBTEXT, wraplength=240, justify="left").pack(anchor="w", pady=(4,0))

        if self.role == "admin":
            btn_frame = tk.Frame(card, bg=self.CARD_BG)
            btn_frame.pack(fill="x", padx=10, pady=(4,8))
            tk.Button(btn_frame, text="✏️ Modifier", font=("Helvetica", 9), bg=self.STAT_BG, fg=self.TEXT,
                      relief="flat", command=lambda f=film: self._edit_film(f)).pack(side="left", padx=(0,6))
            tk.Button(btn_frame, text="🗑️ Supprimer", font=("Helvetica", 9), bg=self.STAT_BG, fg=self.ACCENT,
                      relief="flat", command=lambda f=film: self._delete_film(f)).pack(side="left")

        card.bind("<Enter>", lambda e: card.config(highlightbackground=self.ACCENT))
        card.bind("<Leave>", lambda e: card.config(highlightbackground=self.CARD_BORDER))
        card.bind("<Button-1>", lambda e, f=film: self._open_film(f))

    def _build_search_bar(self, parent):
        bar = tk.Frame(parent, bg=self.CARD_BG, highlightbackground=self.CARD_BORDER, highlightthickness=1)
        bar.pack(fill="x", padx=20, pady=(15,10))

        search_inner = tk.Frame(bar, bg=self.CARD_BG)
        search_inner.pack(side="left", fill="x", expand=True, padx=10, pady=10)

        tk.Label(search_inner, text="🔍", font=("Helvetica", 13), bg=self.CARD_BG, fg=self.SUBTEXT).pack(side="left", padx=(0,5))

        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_inner, textvariable=self.search_var, font=("Helvetica", 12),
                                bg=self.STAT_BG, fg=self.TEXT, insertbackground=self.TEXT, relief="flat", bd=0, width=30)
        search_entry.pack(side="left", ipady=6, padx=5)
        search_entry.insert(0, "Rechercher un film...")
        search_entry.config(fg=self.SUBTEXT)

        def on_focus_in(e):
            if search_entry.get() == "Rechercher un film...":
                search_entry.delete(0, "end")
                search_entry.config(fg=self.TEXT)
        def on_focus_out(e):
            if not search_entry.get():
                search_entry.insert(0, "Rechercher un film...")
                search_entry.config(fg=self.SUBTEXT)

        search_entry.bind("<FocusIn>", on_focus_in)
        search_entry.bind("<FocusOut>", on_focus_out)
        self.search_var.trace("w", lambda *a: self._filter_films())

        # Genre & Année
        tk.Label(bar, text="Genre :", bg=self.CARD_BG, fg=self.SUBTEXT).pack(side="left", padx=(10,5))
        self.genre_var = tk.StringVar(value="Tous")
        ttk.Combobox(bar, textvariable=self.genre_var, values=self.genres, state="readonly", width=12).pack(side="left", padx=5)

        tk.Label(bar, text="Année :", bg=self.CARD_BG, fg=self.SUBTEXT).pack(side="left", padx=(10,5))
        self.annee_var = tk.StringVar(value="Toutes")
        ttk.Combobox(bar, textvariable=self.annee_var, values=self.annees, state="readonly", width=10).pack(side="left", padx=5)

        tk.Button(bar, text="Rechercher", bg=self.ACCENT, fg=self.TEXT, font=("Helvetica", 11, "bold"),
                  command=self._filter_films).pack(side="left", padx=10)

    def _filter_films(self):
        query = self.search_var.get().strip().lower()
        genre = self.genre_var.get()
        annee = self.annee_var.get()

        if query == "rechercher un film...": query = ""

        result = []
        for f in self.tous_les_films:
            if query and query not in f["titre"].lower(): continue
            if genre != "Tous" and f["genre"] != genre: continue
            if annee == "Avant 2020" and f["annee"] >= 2020: continue
            elif annee not in ("Toutes", "Avant 2020") and str(f["annee"]) != annee: continue
            result.append(f)

        self._show_accueil_filtered(result)

    def _show_accueil_filtered(self, films, titre="🔍  Résultats"):
        self._clear_main()
        canvas = tk.Canvas(self.main_frame, bg=self.MAIN_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.main_frame, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        content = tk.Frame(canvas, bg=self.MAIN_BG)
        cw = canvas.create_window((0, 0), window=content, anchor="nw")

        canvas.bind("<Configure>", lambda e: canvas.itemconfig(cw, width=e.width))
        content.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(-1*(e.delta//120), "units"))

        self._build_search_bar(content)
        self._build_film_section(content, titre, films)

    def _build_film_section(self, parent, titre, films):
        tk.Label(parent, text=titre, font=("Helvetica", 15, "bold"), bg=self.MAIN_BG, fg=self.TEXT).pack(anchor="w", padx=25, pady=(20,10))
        tk.Frame(parent, height=2, bg=self.ACCENT).pack(fill="x", padx=25, pady=(0,15))

        if not films:
            tk.Label(parent, text="Aucun film trouvé.", bg=self.MAIN_BG, fg=self.SUBTEXT).pack(padx=25, pady=10)
            return

        grid = tk.Frame(parent, bg=self.MAIN_BG)
        grid.pack(fill="x", padx=20, pady=(0,20))
        for c in range(4):
            grid.columnconfigure(c, weight=1, uniform="film_col")

        for i, film in enumerate(films):
            col = i % 4
            row = i // 4
            self._build_film_card(grid, film, row, col)

    def _build_film_card(self, parent, film, row, col):
        card = tk.Frame(parent, bg=self.CARD_BG, highlightbackground=self.CARD_BORDER,
                        highlightthickness=1, cursor="hand2", width=220, height=330)
        card.grid(row=row, column=col, padx=8, pady=8, sticky="n")
        card.pack_propagate(False)

        img_frame = tk.Frame(card, bg=self.STAT_BG, height=200)
        img_frame.pack(fill="x")
        img_frame.pack_propagate(False)

        try:
            img = Image.open(film.get("image"))
            img = img.resize((220, 200), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            lbl = tk.Label(img_frame, image=photo, bg=self.STAT_BG)
            lbl.image = photo
            lbl.pack(fill="both", expand=True)
        except:
            self._placeholder_img(img_frame, film)

        if film.get("nouveaute"):
            tk.Label(img_frame, text=" 🆕 NOUVEAU ", font=("Helvetica", 8, "bold"),
                     bg=self.ACCENT, fg=self.TEXT).place(x=5, y=5)

        info = tk.Frame(card, bg=self.CARD_BG)
        info.pack(fill="both", expand=True, padx=8, pady=6)

        tk.Label(info, text=film["titre"], font=("Helvetica", 11, "bold"), bg=self.CARD_BG, fg=self.TEXT,
                 wraplength=200, anchor="w").pack(anchor="w")
        tk.Label(info, text=f"{film.get('genre')}  •  {film.get('annee')}", font=("Helvetica", 9),
                 bg=self.CARD_BG, fg=self.SUBTEXT).pack(anchor="w", pady=(2,0))
        tk.Label(info, text=film.get("note"), font=("Helvetica", 10, "bold"),
                 bg=self.CARD_BG, fg="#f39c12").pack(anchor="w", pady=(4,0))

        if self.role == "admin":
            btn_frame = tk.Frame(card, bg=self.CARD_BG)
            btn_frame.pack(fill="x", padx=8, pady=(0,6))
            tk.Button(btn_frame, text="✏️", width=3, bg=self.STAT_BG, fg=self.TEXT,
                      command=lambda f=film: self._edit_film(f)).pack(side="left", padx=(0,4))
            tk.Button(btn_frame, text="🗑️", width=3, bg=self.STAT_BG, fg=self.ACCENT,
                      command=lambda f=film: self._delete_film(f)).pack(side="left")

        card.bind("<Enter>", lambda e: card.config(highlightbackground=self.ACCENT))
        card.bind("<Leave>", lambda e: card.config(highlightbackground=self.CARD_BORDER))
        card.bind("<Button-1>", lambda e, f=film: self._open_film(f))

    def _placeholder_img(self, parent, film, size="normal"):
        ph = tk.Canvas(parent, bg=self.STAT_BG, highlightthickness=0)
        ph.pack(fill="both", expand=True)
        w = 280 if size == "large" else 220
        h = 220 if size == "large" else 200
        ph.create_text(w//2, h//2 - 20, text="🎬", font=("Helvetica", 36 if size == "large" else 28), fill=self.SUBTEXT)
        ph.create_text(w//2, h//2 + 20, text=film["titre"][:20] + "...", 
                       font=("Helvetica", 10 if size == "large" else 9), fill=self.SUBTEXT, width=w-20)

    def _open_film(self, film):
        messagebox.showinfo(
            film["titre"],
            f"Titre   : {film.get('titre')}\n"
            f"Genre   : {film.get('genre')}\n"
            f"Année   : {film.get('annee')}\n"
            f"Note    : {film.get('note')}\n\n"
            f"{film.get('synopsis', 'Pas de synopsis disponible.')}"
        )

    # ═══════════════════════════════════════════════════════════════════════
    #  FONCTIONS CRUD BASE DE DONNÉES
    # ═══════════════════════════════════════════════════════════════════════
    def _refresh_data(self):
        self.tous_les_films = db.get_all_films()
        self.films_nouveautes = [f for f in self.tous_les_films if f.get("nouveaute") == 1]
        self.films_hero = self.films_nouveautes.copy() if self.films_nouveautes else self.tous_les_films[:5]
        self._show_accueil()

    def _add_film(self):
        # Code identique à celui que je t'ai donné précédemment
        win = tk.Toplevel(self.root)
        win.title("➕ Ajouter un film")
        win.geometry("520x680")
        win.configure(bg=self.MAIN_BG)

        entries = {}
        fields = ["titre", "genre", "annee", "note", "synopsis", "image"]
        for field in fields:
            tk.Label(win, text=field.capitalize() + " :", bg=self.MAIN_BG, fg=self.TEXT).pack(pady=(10,2), anchor="w", padx=20)
            e = tk.Entry(win, width=60, bg=self.STAT_BG, fg=self.TEXT)
            e.pack(padx=20, pady=2)
            entries[field] = e

        nouv_var = tk.BooleanVar()
        tk.Checkbutton(win, text="Nouveauté", variable=nouv_var, bg=self.MAIN_BG).pack(anchor="w", padx=20, pady=10)

        def save():
            try:
                if db.ajouter_film(
                    entries["titre"].get(), entries["genre"].get(),
                    int(entries["annee"].get() or 0), entries["note"].get(),
                    entries["synopsis"].get(), entries["image"].get(),
                    1 if nouv_var.get() else 0
                ):
                    messagebox.showinfo("Succès", "Film ajouté !")
                    win.destroy()
                    self._refresh_data()
            except Exception as ex:
                messagebox.showerror("Erreur", str(ex))

        tk.Button(win, text="Enregistrer", bg=self.ACCENT, fg=self.TEXT, font=("Helvetica", 11, "bold"), command=save).pack(pady=20)

    def _edit_film(self, film):
        win = tk.Toplevel(self.root)
        win.title(f"Modifier {film['titre']}")
        win.geometry("520x680")
        win.configure(bg=self.MAIN_BG)

        entries = {}
        fields = ["titre", "genre", "annee", "note", "synopsis", "image"]
        for field in fields:
            tk.Label(win, text=field.capitalize() + " :", bg=self.MAIN_BG, fg=self.TEXT).pack(pady=(10,2), anchor="w", padx=20)
            e = tk.Entry(win, width=60, bg=self.STAT_BG, fg=self.TEXT)
            e.insert(0, str(film.get(field, "")))
            e.pack(padx=20, pady=2)
            entries[field] = e

        nouv_var = tk.BooleanVar(value=bool(film.get("nouveaute")))
        tk.Checkbutton(win, text="Nouveauté", variable=nouv_var, bg=self.MAIN_BG).pack(anchor="w", padx=20, pady=10)

        def save():
            if db.modifier_film(
                film["id"], entries["titre"].get(), entries["genre"].get(),
                int(entries["annee"].get() or 0), entries["note"].get(),
                entries["synopsis"].get(), entries["image"].get(),
                1 if nouv_var.get() else 0
            ):
                messagebox.showinfo("Succès", "Film modifié !")
                win.destroy()
                self._refresh_data()

        tk.Button(win, text="Enregistrer les modifications", bg=self.ACCENT, fg=self.TEXT,
                  font=("Helvetica", 11, "bold"), command=save).pack(pady=20)

    def _delete_film(self, film):
        if messagebox.askyesno("Supprimer", f"Supprimer '{film['titre']}' ?"):
            if db.supprimer_film(film["id"]):
                self._refresh_data()

    # ═══════════════════════════════════════════════════════════════════════
    #  NAVIGATION
    # ═══════════════════════════════════════════════════════════════════════
    def _navigate(self, page):
        self.active_page = page
        self._set_active_btn(page)
        if page == "accueil":
            self._show_accueil()
        else:
            self._show_placeholder(f"Page {page.capitalize()} — à venir 🚧")

    def _show_placeholder(self, text):
        self._clear_main()
        tk.Label(self.main_frame, text=text, font=("Helvetica", 18, "bold"),
                 bg=self.MAIN_BG, fg=self.SUBTEXT).pack(expand=True)

    def _set_active_btn(self, page):
        for p, btn in self.sidebar_buttons.items():
            if p == page:
                btn.config(bg=self.CARD_BG, fg=self.ACCENT)
            else:
                btn.config(bg=self.SIDEBAR_BG, fg=self.TEXT)

    def _clear_main(self):
        for w in self.main_frame.winfo_children():
            w.destroy()

    def _logout(self):
        if messagebox.askyesno("Déconnexion", "Voulez-vous vraiment vous déconnecter ?"):
            if self.hero_job:
                self.root.after_cancel(self.hero_job)
            self.root.destroy()


# ── Lancement standalone ───────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = Home(root, username="Admin", role="admin")
    root.mainloop()