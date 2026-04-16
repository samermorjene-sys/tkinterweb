import mysql.connector
from mysql.connector import Error
import hashlib

def get_connection():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",          # par défaut XAMPP
            password="",          # vide par défaut
            database="shahid_db"
        )
        return conn
    except Error as e:
        print("Erreur connexion DB :", e)
        return None

# ====================== UTILISATEURS ======================
def inserer_utilisateur(prenom, nom, email, pw):
    conn = get_connection()
    if not conn: return False
    cursor = conn.cursor()
    hashed = hashlib.sha256(pw.encode()).hexdigest()
    try:
        cursor.execute("""
            INSERT INTO utilisateurs (prenom, nom, email, password, role)
            VALUES (%s, %s, %s, %s, 'user')
        """, (prenom, nom, email, hashed))
        conn.commit()
        return True
    except Error as e:
        if "Duplicate entry" in str(e):
            return False  # email déjà pris
        return False
    finally:
        conn.close()

def verifier_login(email, pw):
    conn = get_connection()
    if not conn: return None
    cursor = conn.cursor(dictionary=True)
    hashed = hashlib.sha256(pw.encode()).hexdigest()
    cursor.execute("""
        SELECT prenom, nom, role 
        FROM utilisateurs 
        WHERE email = %s AND password = %s
    """, (email, hashed))
    user = cursor.fetchone()
    conn.close()
    return user

# ====================== FILMS ======================
def get_all_films():
    conn = get_connection()
    if not conn: return []
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM films ORDER BY annee DESC")
    films = cursor.fetchall()
    conn.close()
    return films

def ajouter_film(titre, genre, annee, note, synopsis, image, nouveaute=0):
    conn = get_connection()
    if not conn: return False
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO films (titre, genre, annee, note, synopsis, image, nouveaute)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (titre, genre, annee, note, synopsis, image, nouveaute))
        conn.commit()
        return True
    finally:
        conn.close()

def modifier_film(film_id, titre, genre, annee, note, synopsis, image, nouveaute):
    conn = get_connection()
    if not conn: return False
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE films 
            SET titre=%s, genre=%s, annee=%s, note=%s, synopsis=%s, image=%s, nouveaute=%s
            WHERE id=%s
        """, (titre, genre, annee, note, synopsis, image, nouveaute, film_id))
        conn.commit()
        return True
    finally:
        conn.close()

def supprimer_film(film_id):
    conn = get_connection()
    if not conn: return False
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM films WHERE id = %s", (film_id,))
        conn.commit()
        return True
    finally:
        conn.close()