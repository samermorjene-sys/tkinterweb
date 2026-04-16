import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageDraw
import re
import connexion as db


class ShahidRegister:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("ShAHID — Créer un compte")
        self.root.geometry("1100x750")
        self.root.resizable(False, False)

        # Couleurs
        self.ACCENT      = "#E50914"
        self.HOVER_BTN   = "#ff1f2b"
        self.TEXT        = "#ffffff"
        self.SUBTEXT     = "#bbbbbb"
        self.CARD_BG     = "#1a1a2e"
        self.CARD_BORDER = "#2a2a4e"
        self.FIELD_CLR   = "#0f0f23"
        self.FIELD_BD    = "#3a3a6e"

        self.show_pw      = False
        self.show_confirm = False
        self.bg_photo     = None

        self._build_ui()
        self.root.mainloop()

    # ───────────────── UI ─────────────────
    def _build_ui(self):
        self.canvas = tk.Canvas(self.root, width=1100, height=750, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self._load_background()
        self._create_register_card()

    def _load_background(self):
        try:
            img = Image.open(r"C:\Users\User\Downloads\ps1-tkinter-main\ps1-tkinter-main\image\mov2.jpg")
        except FileNotFoundError:
            img = self._make_gradient_bg()

        img = img.resize((1100, 750), Image.LANCZOS)

        overlay = Image.new("RGBA", img.size, (0, 0, 0, 130))
        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

        self.bg_photo = ImageTk.PhotoImage(img)
        self.canvas.create_image(0, 0, anchor="nw", image=self.bg_photo)

    def _make_gradient_bg(self):
        img = Image.new("RGB", (1100, 750))
        draw = ImageDraw.Draw(img)
        for y in range(750):
            r = int(10 + 10 * y / 750)
            g = int(10 - 5 * y / 750)
            b = int(40 + 40 * y / 750)
            draw.line([(0, y), (1100, y)], fill=(r, g, b))
        return img

    def _create_register_card(self):
        card = tk.Frame(self.root, bg=self.CARD_BG,
                        highlightbackground=self.CARD_BORDER,
                        highlightthickness=1)

        self.canvas.create_window(550, 375, anchor="center",
                                 window=card, width=440, height=620)

        self._populate_card(card)

    # ───────────────── FORM ─────────────────
    def _populate_card(self, card):
        tk.Label(card, text="ShAHID", font=("Georgia", 28, "bold"),
                 bg=self.CARD_BG, fg=self.ACCENT).place(x=40, y=28)

        tk.Label(card, text="Créez votre compte gratuitement.",
                 font=("Helvetica", 10), bg=self.CARD_BG, fg=self.SUBTEXT).place(x=40, y=70)

        tk.Frame(card, height=1, bg=self.CARD_BORDER).place(x=40, y=98, width=360)

        # Champs
        self.fname_entry = self._entry(card, 140, 40, "Jean")
        self.lname_entry = self._entry(card, 140, 240, "Dupont")
        self.email_entry = self._entry(card, 230, 40, "vous@exemple.com")
        self.pw_entry    = self._entry(card, 320, 40, "", is_password=True)
        self.confirm_entry = self._entry(card, 410, 40, "", is_password=True)

        # Bouton
        tk.Button(card, text="Créer mon compte",
                  bg=self.ACCENT, fg=self.TEXT,
                  command=self._register).place(x=40, y=476, width=360, height=46)

        # Lien login
        tk.Label(card, text="Déjà un compte ?",
                 bg=self.CARD_BG, fg=self.SUBTEXT).place(x=40, y=540)

        login_lbl = tk.Label(card, text="Se connecter",
                             fg=self.ACCENT, cursor="hand2")
        login_lbl.place(x=180, y=540)
        login_lbl.bind("<Button-1>", lambda e: self.open_login())

    def _entry(self, parent, y, x, placeholder, is_password=False):
        entry = tk.Entry(parent)
        entry.place(x=x, y=y, width=160 if x != 40 else 360, height=40)
        if placeholder:
            entry.insert(0, placeholder)
        if is_password:
            entry.config(show="*")
        return entry

    # ───────────────── LOGIQUE ─────────────────
    def _register(self):
        fname   = self.fname_entry.get().strip()
        lname   = self.lname_entry.get().strip()
        email   = self.email_entry.get().strip()
        pw      = self.pw_entry.get().strip()
        confirm = self.confirm_entry.get().strip()

        # VALIDATION
        if not fname or fname == "Jean":
            messagebox.showerror("Erreur", "Prénom requis")
            return
        if not lname or lname == "Dupont":
            messagebox.showerror("Erreur", "Nom requis")
            return
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            messagebox.showerror("Erreur", "Email invalide")
            return
        if len(pw) < 6:
            messagebox.showerror("Erreur", "Mot de passe trop court")
            return
        if pw != confirm:
            messagebox.showerror("Erreur", "Mots de passe différents")
            return

        # INSERT DB
        success = db.inserer_utilisateur(fname, lname, email, pw)

        if success:
            messagebox.showinfo("Succès", "Compte créé !")

            self.root.destroy()
            from login import PageLogin
            PageLogin()
        else:
            messagebox.showerror("Erreur", "Email déjà utilisé ou erreur DB")

    # ───────────────── NAVIGATION ─────────────────
    def open_login(self):
      self.root.destroy()
      import login
      login.PageLogin()


if __name__ == "__main__":
    ShahidRegister()