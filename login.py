import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageDraw
import connexion as db


class PageLogin:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ShAHID — Sign In")
        self.root.geometry("1100x700")
        self.root.resizable(False, False)

        # ─── Couleurs ─────────────────────────────────────
        self.ACCENT     = "#E50914"
        self.HOVER_BTN  = "#ff1f2b"
        self.TEXT       = "#ffffff"
        self.SUBTEXT    = "#bbbbbb"
        self.CARD_BG    = "#1a1a2e"
        self.CARD_BORDER = "#2a2a4e"
        self.FIELD_CLR  = "#0f0f23"
        self.FIELD_BD   = "#3a3a6e"

        self.show_pw = False
        self.bg_photo = None

        self._build_ui()
        self.root.mainloop()

    def _build_ui(self):
        self.canvas = tk.Canvas(self.root, width=1100, height=700, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self._load_background()
        self._create_login_card()

    # ─── Fond d'écran ─────────────────────────────────────
    def _load_background(self):
        try:
            img = Image.open(r"C:\Users\User\Downloads\ps1-tkinter-main\ps1-tkinter-main\image\mov2.jpg")
        except FileNotFoundError:
            img = self._make_gradient_bg()

        img = img.resize((1100, 700), Image.LANCZOS)

        overlay = Image.new("RGBA", img.size, (0, 0, 0, 120))
        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

        self.bg_photo = ImageTk.PhotoImage(img)
        self.canvas.create_image(0, 0, anchor="nw", image=self.bg_photo)

    def _make_gradient_bg(self):
        img = Image.new("RGB", (1100, 700))
        draw = ImageDraw.Draw(img)
        for y in range(700):
            r = int(10 + 10 * y / 700)
            g = int(10 - 5 * y / 700)
            b = int(40 + 40 * y / 700)
            draw.line([(0, y), (1100, y)], fill=(r, g, b))
        return img

    # ─── Carte de connexion ───────────────────────────────
    def _create_login_card(self):
        card = tk.Frame(self.root, bg=self.CARD_BG,
                        highlightbackground=self.CARD_BORDER,
                        highlightthickness=1)

        self.canvas.create_window(550, 350, anchor="center",
                                  window=card, width=420, height=500)

        self._populate_card(card)

    def _populate_card(self, card):
        tk.Label(card, text="ShAHID", font=("Georgia", 28, "bold"),
                 bg=self.CARD_BG, fg=self.ACCENT).place(x=40, y=34)

        tk.Label(card, text="Bienvenue ! Connectez-vous à votre compte.",
                 font=("Helvetica", 10), bg=self.CARD_BG, fg=self.SUBTEXT).place(x=40, y=76)

        tk.Frame(card, height=1, bg=self.CARD_BORDER).place(x=40, y=106, width=340)

        # Email
        self._field_label(card, "Adresse e-mail", 126)
        self.email_var = tk.StringVar()
        self.email_entry = self._styled_entry(card, self.email_var, 150, "vous@exemple.com")

        # Mot de passe
        self._field_label(card, "Mot de passe", 218)
        self.pw_var = tk.StringVar()
        self.pw_entry = self._styled_pw_entry(card, self.pw_var, 242)

        # Bouton Connexion
        self.signin_btn = tk.Button(
            card, text="Se connecter",
            font=("Helvetica", 12, "bold"),
            bg=self.ACCENT, fg=self.TEXT,
            activebackground=self.HOVER_BTN,
            activeforeground=self.TEXT,
            relief="flat", bd=0, cursor="hand2",
            command=self._login
        )
        self.signin_btn.place(x=40, y=312, width=340, height=46)

        self.signin_btn.bind("<Enter>", lambda e: self.signin_btn.config(bg=self.HOVER_BTN))
        self.signin_btn.bind("<Leave>", lambda e: self.signin_btn.config(bg=self.ACCENT))

        # Lien Créer un compte
        bottom = tk.Frame(card, bg=self.CARD_BG)
        bottom.place(x=40, y=398, width=340)

        tk.Label(bottom, text="Pas encore de compte ? ",
                 font=("Helvetica", 10), bg=self.CARD_BG, fg=self.SUBTEXT).pack(side="left")

        signup = tk.Label(bottom, text="Créer un compte",
                          font=("Helvetica", 10, "bold", "underline"),
                          bg=self.CARD_BG, fg=self.ACCENT, cursor="hand2")
        signup.pack(side="left")
        signup.bind("<Button-1>", lambda e: self.open_register())

    # ─── Helpers ──────────────────────────────────────────
    def _field_label(self, parent, text, y):
        tk.Label(parent, text=text, font=("Helvetica", 10, "bold"),
                 bg=self.CARD_BG, fg=self.SUBTEXT).place(x=40, y=y)

    def _styled_entry(self, parent, var, y, placeholder):
        frame = tk.Frame(parent, bg=self.FIELD_BD)
        frame.place(x=40, y=y, width=340, height=40)

        inner = tk.Frame(frame, bg=self.FIELD_CLR)
        inner.place(x=1, y=1, width=338, height=38)

        entry = tk.Entry(inner, textvariable=var, font=("Helvetica", 11),
                         bg=self.FIELD_CLR, fg=self.TEXT,
                         insertbackground=self.TEXT, relief="flat", bd=0)
        entry.pack(fill="both", expand=True, padx=8, pady=8)

        entry.insert(0, placeholder)
        entry.config(fg=self.SUBTEXT)

        def on_focus_in(e):
            if entry.get() == placeholder:
                entry.delete(0, "end")
                entry.config(fg=self.TEXT)
            frame.config(bg=self.ACCENT)

        def on_focus_out(e):
            if not entry.get():
                entry.insert(0, placeholder)
                entry.config(fg=self.SUBTEXT)
            frame.config(bg=self.FIELD_BD)

        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

        return entry

    def _styled_pw_entry(self, parent, var, y):
        frame = tk.Frame(parent, bg=self.FIELD_BD)
        frame.place(x=40, y=y, width=340, height=40)

        inner = tk.Frame(frame, bg=self.FIELD_CLR)
        inner.place(x=1, y=1, width=338, height=38)

        entry = tk.Entry(inner, textvariable=var, font=("Helvetica", 11),
                         bg=self.FIELD_CLR, fg=self.TEXT,
                         insertbackground=self.TEXT, relief="flat", bd=0, show="•")
        entry.place(x=8, y=0, width=290, height=38)

        ph = "••••••••"
        entry.insert(0, ph)
        entry.config(fg=self.SUBTEXT, show="")

        def pw_focus_in(e):
            if entry.get() == ph:
                entry.delete(0, "end")
                entry.config(fg=self.TEXT, show="•")
            frame.config(bg=self.ACCENT)

        def pw_focus_out(e):
            if not entry.get():
                entry.insert(0, ph)
                entry.config(fg=self.SUBTEXT, show="")
            frame.config(bg=self.FIELD_BD)

        entry.bind("<FocusIn>", pw_focus_in)
        entry.bind("<FocusOut>", pw_focus_out)

        self.eye_lbl = tk.Label(inner, text="👁", font=("Helvetica", 13),
                                bg=self.FIELD_CLR, fg=self.SUBTEXT, cursor="hand2")
        self.eye_lbl.place(x=302, y=7)
        self.eye_lbl.bind("<Button-1>", lambda e: self._toggle_pw(entry))

        return entry

    def _toggle_pw(self, entry):
        self.show_pw = not self.show_pw
        if self.show_pw:
            entry.config(show="")
            self.eye_lbl.config(fg=self.ACCENT)
        else:
            entry.config(show="•")
            self.eye_lbl.config(fg=self.SUBTEXT)

    # ─── LOGIN ───────────────────────────────────
    def _login(self):
        email = self.email_entry.get().strip()
        pw = self.pw_entry.get().strip()

        if email in ("", "vous@exemple.com") or pw in ("", "••••••••"):
            messagebox.showerror("Erreur", "Veuillez remplir tous les champs.")
            return

        result = db.verifier_login(email, pw)

        if result:
            messagebox.showinfo("Succès", f"Bienvenue {result['prenom']} {result['nom']}")

            self.root.destroy()

            from home import Home
            root = tk.Tk()
            Home(root, result['nom'], result['role'])
            root.mainloop()

        else:
            messagebox.showerror("Erreur", "Email ou mot de passe incorrect.")

    # ─── REGISTER ────────────────────────────────
    def open_register(self):
       self.root.destroy()
       import inscription
       inscription.ShahidRegister()


if __name__ == "__main__":
    PageLogin()