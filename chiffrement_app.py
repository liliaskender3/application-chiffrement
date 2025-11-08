import tkinter as tk
from tkinter import ttk, messagebox
import string
import numpy as np
import math 
import random 
import sys 

# --- CONFIGURATION GLOBALE ---
alphabet = list(string.ascii_uppercase)
ALPHABET_SIZE = 26
HALF_ALPHABET_SIZE = ALPHABET_SIZE // 2 # 13
MOD = 26 # Pour Hill

# --- PRÉ-CALCUL MATRICE DE VIGENÈRE ---
matrix_vigenere = []
first_row = [' '] + alphabet
matrix_vigenere.append(first_row)
for i in range(ALPHABET_SIZE):
    row_letter = alphabet[i]
    shifted_row = alphabet[i:] + alphabet[:i]
    row = [row_letter] + shifted_row
    matrix_vigenere.append(row)

# --- FONCTIONS UTILES GLOBALES ---

def center_window(fenetre):
    """Centre la fenêtre de l'application sur l'écran."""
    fenetre.update_idletasks()
    width = fenetre.winfo_width()
    height = fenetre.winfo_height()
    screen_width = fenetre.winfo_screenwidth()
    screen_height = fenetre.winfo_screenheight()
    x = (screen_width // 2) - (width // 2)
    y = (screen_height // 2) - (height // 2)
    fenetre.geometry(f'{width}x{height}+{x}+{y}')
    
def keep_letters_only(s):
    """Garde uniquement les lettres (converties en majuscules)."""
    return ''.join(ch.upper() for ch in s if ch.isalpha())

def repeat_key_to_length(key, length):
    """Répète la clé pour qu'elle corresponde à la longueur du message (utilisé pour Vigenère/Vernam pratique)."""
    if not key:
        return ""
    return (key * ((length // len(key)) + 1))[:length]

# --- FONCTIONS DE CHIFFREMENT ---

# César
def chiffrer_cesar(message, decalage=3):
    resultat = ""
    for char in message:
        if 'A' <= char <= 'Z':
            decalage_reel = (ord(char) - ord('A') + decalage) % ALPHABET_SIZE
            resultat += chr(decalage_reel + ord('A'))
        elif 'a' <= char <= 'z':
            decalage_reel = (ord(char) - ord('a') + decalage) % ALPHABET_SIZE
            resultat += chr(decalage_reel + ord('a'))
        else:
            resultat += char
    return resultat

def dechiffrer_cesar(message, decalage=3):
    return chiffrer_cesar(message, -decalage)

# Polybe
matrice_polybe = np.full((6, 6), '', dtype=object)
matrice_polybe[0, 0] = ' '
matrice_polybe[0, 1:] = [str(i) for i in range(1, 6)]
matrice_polybe[1:, 0] = [str(i) for i in range(1, 6)]
lettre_vers_coord_polybe = {}
coord_vers_lettre_polybe = {}
def generer_grille_polybe(cle=""):
    global lettre_vers_coord_polybe, coord_vers_lettre_polybe, matrice_polybe
    alphabet_standard = [c for c in string.ascii_uppercase if c != 'W']
    cle = keep_letters_only(cle).replace('W', '') 
    ordre_des_lettres = []
    for char in cle:
        if char.isalpha() and char not in ordre_des_lettres:
            ordre_des_lettres.append(char)
    for char in alphabet_standard:
        if char not in ordre_des_lettres:
            ordre_des_lettres.append(char)
    lettre_vers_coord_polybe.clear()
    coord_vers_lettre_polybe.clear()
    index = 0
    for i in range(1, 6):
        for j in range(1, 6):
            lettre = ordre_des_lettres[index]
            matrice_polybe[i, j] = lettre
            coord = str(i) + str(j)
            lettre_vers_coord_polybe[lettre] = coord
            coord_vers_lettre_polybe[coord] = lettre
            index += 1
generer_grille_polybe("") 
def chiffrer_polybe(message):
    message = message.upper()
    resultat = ""
    for c in message:
        if c == 'W': c = 'V' 
        if c in lettre_vers_coord_polybe:
            resultat += lettre_vers_coord_polybe[c]
        elif not c.isspace():
            resultat += c
    return resultat
def dechiffrer_polybe(code):
    resultat = ""
    i = 0
    while i < len(code):
        if code[i].isdigit() and i + 1 < len(code) and code[i+1].isdigit():
            paire = code[i:i+2]
            if paire in coord_vers_lettre_polybe:
                resultat += coord_vers_lettre_polybe[paire]
            else:
                resultat += code[i:i+2] 
            i += 2
        else:
            resultat += code[i]
            i += 1
    return resultat

# Atbash
def chiffrer_atbash(message):
    resultat = ""
    for char in message:
        if 'A' <= char <= 'Z':
            pos = ord(char) - ord('A')
            decalage_reel = ALPHABET_SIZE - 1 - pos
            resultat += chr(decalage_reel + ord('A'))
        elif 'a' <= char <= 'z':
            pos = ord(char) - ord('a')
            decalage_reel = ALPHABET_SIZE - 1 - pos
            resultat += chr(decalage_reel + ord('a'))
        else:
            resultat += char
    return resultat
    
# Atbah
ALPHABET_ATBAH_CLAIRE = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ALPHABET_ATBAH_CHIFFRE = "IHGFNDCBARQPOEMLKJZYXWVUTS" 
ATBAH_CHIFFREMENT_MAP = dict(zip(ALPHABET_ATBAH_CLAIRE, ALPHABET_ATBAH_CHIFFRE))
ATBAH_DECHIFFREMENT_MAP = dict(zip(ALPHABET_ATBAH_CHIFFRE, ALPHABET_ATBAH_CLAIRE))
def chiffrer_atbah(message):
    resultat = ""
    for char in message:
        if 'A' <= char <= 'Z':
            resultat += ATBAH_CHIFFREMENT_MAP.get(char, char)
        elif 'a' <= char <= 'z':
            chiffre_maj = ATBAH_CHIFFREMENT_MAP.get(char.upper(), char.upper())
            resultat += chiffre_maj.lower()
        else:
            resultat += char
    return resultat
def dechiffrer_atbah(message):
    resultat = ""
    for char in message:
        if 'A' <= char <= 'Z':
            resultat += ATBAH_DECHIFFREMENT_MAP.get(char, char)
        elif 'a' <= char <= 'z':
            dechiffre_maj = ATBAH_DECHIFFREMENT_MAP.get(char.upper(), char.upper())
            resultat += dechiffre_maj.lower()
        else:
            resultat += char
    return resultat

# Albam
def chiffrer_albam_corrige(message):
    resultat = ""
    ALPHABET_STANDARD = string.ascii_uppercase
    A2_chiffre = ALPHABET_STANDARD[HALF_ALPHABET_SIZE:] 
    A1_chiffre = ALPHABET_STANDARD[:HALF_ALPHABET_SIZE] 
    ALBAM_CHIFFRE = A2_chiffre + A1_chiffre 
    ALBAM_MAP = dict(zip(ALPHABET_STANDARD, ALBAM_CHIFFRE))
    for char in message:
        if 'A' <= char <= 'Z':
            resultat += ALBAM_MAP.get(char, char)
        elif 'a' <= char <= 'z':
            chiffre_maj = ALBAM_MAP.get(char.upper(), char.upper())
            resultat += chiffre_maj.lower()
        else:
            resultat += char
    return resultat
dechiffrer_albam_corrige = chiffrer_albam_corrige

# Vigenère
def chiffrer_vigenere(message_raw, key_raw):
    message = keep_letters_only(message_raw)
    key = keep_letters_only(key_raw)
    if not message or not key: return ""
    key_aligned = repeat_key_to_length(key, len(message))
    chiffre = ""
    for i in range(len(message)):
        m = message[i]
        k = key_aligned[i]
        try:
            row = alphabet.index(k) + 1
            col = alphabet.index(m) + 1
            c = matrix_vigenere[row][col]
            chiffre += c
        except ValueError:
            chiffre += '#' 
    return chiffre

def dechiffrer_vigenere(message_raw, key_raw):
    chiffre = keep_letters_only(message_raw)
    key = keep_letters_only(key_raw)
    if not chiffre or not key: return ""
    key_aligned = repeat_key_to_length(key, len(chiffre))
    message_dechiffre = ""
    for i in range(len(chiffre)):
        c = chiffre[i]
        k = key_aligned[i]
        try:
            row_index = alphabet.index(k) + 1
            row = matrix_vigenere[row_index]
            col_index_in_shifted_row = row[1:].index(c) 
            col_index = col_index_in_shifted_row + 1 
            m = matrix_vigenere[0][col_index]
            message_dechiffre += m
        except ValueError:
            message_dechiffre += '?'
    return message_dechiffre

# Vernam (Addition Modulo 26)
def chiffrer_vernam_mod26(message_raw, key_raw):
    """Chiffrement de Vernam (Addition Modulo 26) selon C = (X + K) mod 26."""
    message = keep_letters_only(message_raw)
    key = keep_letters_only(key_raw)
    if not message or not key: return ""

    key_aligned = repeat_key_to_length(key, len(message))
    
    resultat = []
    
    for i in range(len(message)):
        m_index = alphabet.index(message[i])
        k_index = alphabet.index(key_aligned[i])
        
        # Chiffrement : C = (M + K) mod 26
        c_index = (m_index + k_index) % ALPHABET_SIZE
        resultat.append(alphabet[c_index])
            
    return "".join(resultat)

def dechiffrer_vernam_mod26(chiffre_raw, key_raw):
    """Déchiffrement de Vernam (Soustraction Modulo 26) selon X = (C - K) mod 26."""
    chiffre = keep_letters_only(chiffre_raw)
    key = keep_letters_only(key_raw)
    if not chiffre or not key: return ""

    key_aligned = repeat_key_to_length(key, len(chiffre))
    
    resultat = []
    
    for i in range(len(chiffre)):
        c_index = alphabet.index(chiffre[i])
        k_index = alphabet.index(key_aligned[i])
        
        # Déchiffrement : X = (C - K) mod 26
        m_index = (c_index - k_index) % ALPHABET_SIZE
        resultat.append(alphabet[m_index])
            
    return "".join(resultat)
    
# Chiffrement de Hill
# [Reste des fonctions HILL]
def text_to_numbers(s):
    return [alphabet.index(c) for c in s]
def numbers_to_text(nums):
    return ''.join(alphabet[n % MOD] for n in nums)
def matrix_minor(matrix, i, j):
    return [row[:j] + row[j+1:] for k,row in enumerate(matrix) if k!=i]
def determinant(matrix):
    n = len(matrix)
    if n == 1: return matrix[0][0]
    if n == 2: return matrix[0][0]*matrix[1][1] - matrix[0][1]*matrix[1][0]
    det = 0
    for col in range(n):
        sign = -1 if (col % 2)==1 else 1
        sub = matrix_minor(matrix, 0, col)
        det += sign * matrix[0][col] * determinant(sub)
    return det
def matrix_cofactor(matrix):
    n = len(matrix)
    cof = [[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            minor = matrix_minor(matrix, i, j)
            cof[i][j] = ((-1)**(i+j)) * determinant(minor)
    return cof
def transpose(matrix):
    return [list(row) for row in zip(*matrix)]
def matrix_mod(matrix, m=MOD):
    return [[(x % m) for x in row] for row in matrix]
def mat_mul(A, B):
    p = len(A)
    q = len(A[0])
    r = len(B[0])
    C = [[0]*r for _ in range(p)]
    for i in range(p):
        for j in range(r):
            s = 0
            for k in range(q):
                s += A[i][k] * B[k][j]
            C[i][j] = s
            C[i][j] %= MOD 
    return C
def matrix_from_key(key, n):
    nums = text_to_numbers(key)
    mat = []
    idx = 0
    for i in range(n):
        row = []
        for j in range(n):
            row.append(nums[idx])
            idx += 1
        mat.append(row)
    return mat
def gcd(a,b):
    while b:
        a,b = b, a%b
    return abs(a)
def modinv(a, m):
    a = a % m
    if a == 0: return None
    t0, t1 = 0, 1
    r0, r1 = m, a
    while r1 != 0:
        q = r0 // r1
        r0, r1 = r1, r0 - q*r1
        t0, t1 = t1, t0 - q*t1
    if r0 != 1: return None
    inv = t0 % m
    return inv
def matrix_mod_inv(matrix, m=MOD):
    n = len(matrix)
    det = determinant(matrix)
    det_mod = det % m
    inv_det = modinv(det_mod, m)
    if inv_det is None: return None
    cof = matrix_cofactor(matrix)
    adj = transpose(cof)
    inv = [[(inv_det * adj[i][j]) % m for j in range(n)] for i in range(n)]
    return inv
def encrypt_block(key_mat, block_nums):
    n = len(key_mat)
    res = [0] * n
    for i in range(n):
        s = 0
        for j in range(n):
            s += key_mat[i][j] * block_nums[j]
        res[i] = s % MOD
    return res
def decrypt_block(inv_key_mat, block_nums):
    n = len(inv_key_mat)
    res = [0] * n
    for i in range(n):
        s = 0
        for j in range(n):
            s += inv_key_mat[i][j] * block_nums[j]
        res[i] = s % MOD
    return res
def chiffrer_hill(text, key):
    text = keep_letters_only(text)
    key = keep_letters_only(key)
    if not text or not key: return "Erreur: Message ou clé manquante.", None
    key_len = len(key)
    n = int(math.ceil(math.sqrt(key_len)))
    needed = n*n - key_len
    if needed > 0: key = key + 'X'*needed
    try: key_mat = matrix_from_key(key, n)
    except IndexError: return "Erreur lors de la construction de la matrice clé. La clé est peut-être trop courte/longue malgré le padding.", None
    det = determinant(key_mat)
    det_mod = det % MOD
    if gcd(det_mod, MOD) != 1: return "Erreur: Le déterminant de la matrice clé n'est pas inversible modulo 26. Déchiffrement impossible. (gcd({}, 26) != 1)".format(det_mod), None
    text_len = len(text)
    remainder = text_len % n
    if remainder != 0:
        pad = n - remainder
        text = text + 'X'*pad
    key_mod = matrix_mod(key_mat, MOD)
    blocks = [text[i:i+n] for i in range(0, len(text), n)]
    cipher_nums = []
    for block in blocks:
        nums = text_to_numbers(block)
        res = encrypt_block(key_mod, nums)
        cipher_nums.extend(res)
    cipher_text = numbers_to_text(cipher_nums)
    details = {
        'n': n, 'Key_used': key, 'Text_used': text, 'Key_matrix': key_mod, 'Det_mod': det_mod
    }
    return cipher_text, details
def dechiffrer_hill(cipher, key):
    cipher = keep_letters_only(cipher)
    key = keep_letters_only(key)
    if not cipher or not key: return "Erreur: Message ou clé manquante.", None
    key_len = len(key)
    n = int(math.ceil(math.sqrt(key_len)))
    needed = n*n - key_len
    if needed > 0: key = key + 'X'*needed
    try: key_mat = matrix_from_key(key, n)
    except IndexError: return "Erreur lors de la construction de la matrice clé.", None
    inv_key = matrix_mod_inv(key_mat, MOD)
    if inv_key is None:
        det = determinant(key_mat)
        det_mod = det % MOD
        return "Impossible de déchiffrer: la clé n'a pas d'inverse modulo 26. (gcd({}, 26) != 1)".format(det_mod), None
    cipher_len = len(cipher)
    remainder = cipher_len % n
    if remainder != 0:
        pad = n - remainder
        cipher = cipher + 'X'*pad
    blocks = [cipher[i:i+n] for i in range(0, len(cipher), n)]
    plain_nums = []
    for block in blocks:
        nums = text_to_numbers(block)
        res = decrypt_block(inv_key, nums)
        plain_nums.extend(res)
    plain_text = numbers_to_text(plain_nums)
    details = {
        'n': n, 'Key_used': key, 'Cipher_used': cipher, 'Inv_Key_matrix': inv_key
    }
    return plain_text, details

# ---------------- CHIFFREMENT DE DELASTELLE (BIFIDE) ----------------

def chiffrer_delastelle(message_raw, periode_raw, cle_polybe_raw=""):
    
    message = keep_letters_only(message_raw).replace('W', 'V')
    
    if cle_polybe_raw: generer_grille_polybe(cle_polybe_raw)
    else: generer_grille_polybe("")
        
    try:
        periode = int(periode_raw)
        if periode <= 0: return "Erreur: La période doit être un entier supérieur à 0.", None
    except ValueError: return "Erreur: La période doit être un entier valide.", None
        
    if not message: return "Erreur: Message vide.", None

    # 1. SUBSTITUTION PAR POLYBE (Lettres -> Coordonnées)
    coords_str = ""
    for char in message:
        if char in lettre_vers_coord_polybe:
            coords_str += lettre_vers_coord_polybe[char]
    
    # Padding si nécessaire pour que la longueur des coordonnées soit un multiple de 2 * periode
    n_coords = len(coords_str)
    len_block_coord = periode * 2
    
    if n_coords % len_block_coord != 0:
        # On ajoute des coordonnées pour compléter le dernier bloc
        # La lettre de padding est souvent 'X' ou 'Z', utilisons 'X'
        pad_len = len_block_coord - (n_coords % len_block_coord)
        lettre_pad = 'X'
        coord_pad = lettre_vers_coord_polybe.get(lettre_pad, '11') # Coordonnée par défaut
        
        # Le padding est un peu délicat. Pour Bifide, il est plus simple de padder le message clair
        # pour que sa longueur soit multiple de la période.
        len_msg = len(message)
        if len_msg % periode != 0:
            pad_msg_len = periode - (len_msg % periode)
            message += lettre_pad * pad_msg_len
            
        # Refaire la substitution avec le message paddé
        coords_str = ""
        for char in message:
            if char in lettre_vers_coord_polybe:
                coords_str += lettre_vers_coord_polybe[char]
        n_coords = len(coords_str)

    # Re-calcul des coordonnées après padding
    n_coords = len(coords_str)
    
    # 2. TRANSPOSITION (Lecture horizontale/Écriture en colonnes)
    
    lignes = [coords_str[i] for i in range(0, n_coords, 2)]
    colonnes = [coords_str[i] for i in range(1, n_coords, 2)]
    
    coords_concatenees = lignes + colonnes
    
    # 3. RE-SUBSTITUTION PAR POLYBE (Coordonnées transposées -> Chiffre)
    chiffre_final = ""
    for i in range(0, n_coords, 2):
        coord_paire = coords_concatenees[i] + coords_concatenees[i+1]
        if coord_paire in coord_vers_lettre_polybe:
            chiffre_final += coord_vers_lettre_polybe[coord_paire]
        else:
            chiffre_final += '?' 
            
    # Génération des détails pour l'affichage dans le tableau
    details = {
        'Message_filtre': message,
        'Période': periode,
        'N_coords': n_coords,
        'Coords_str': coords_str,
        'Lignes': lignes,
        'Colonnes': colonnes,
        'Coords_concatenees': coords_concatenees,
        'Grille_Polybe': "Personnalisée" if cle_polybe_raw else "Standard"
    }
    
    return chiffre_final, details


def dechiffrer_delastelle(chiffre_raw, periode_raw, cle_polybe_raw=""):
    
    chiffre = keep_letters_only(chiffre_raw).replace('W', 'V')
    
    if cle_polybe_raw: generer_grille_polybe(cle_polybe_raw)
    else: generer_grille_polybe("")
        
    try:
        periode = int(periode_raw)
        if periode <= 0: return "Erreur: La période doit être un entier supérieur à 0.", None
    except ValueError: return "Erreur: La période doit être un entier valide.", None
        
    if not chiffre: return "Erreur: Texte chiffré vide.", None
        
    # 1. SUBSTITUTION PAR POLYBE (Chiffre -> Coordonnées transposées)
    coords_chiffre_str = ""
    for char in chiffre:
        if char in lettre_vers_coord_polybe:
            coords_chiffre_str += lettre_vers_coord_polybe[char]
            
    n_coords = len(coords_chiffre_str)
    if n_coords % 2 != 0:
        return "Erreur: Le texte chiffré ne donne pas un nombre pair de coordonnées (paire de lettres incomplète).", None
    
    # Padding: Le message chiffré DOIT avoir une longueur de lettres (et donc de 2*lettres coordonnées) multiple de la période.
    # Dans le déchiffrement, on s'attend à ce que le message chiffré soit déjà paddé.
    len_block_coord = periode * 2
    if n_coords % len_block_coord != 0:
        return f"Erreur de longueur : Le nombre de coordonnées ({n_coords}) doit être un multiple de 2 x Période ({len_block_coord}).", None
        
    # 2. INVERSE DE LA TRANSPOSITION (Répartition des coordonnées)
    
    longueur_moitie = n_coords // 2
    
    lignes_concatenees = coords_chiffre_str[:longueur_moitie]
    colonnes_concatenees = coords_chiffre_str[longueur_moitie:]
    
    coords_originales = []
    for i in range(longueur_moitie):
        coords_originales.append(lignes_concatenees[i])
        coords_originales.append(colonnes_concatenees[i])
        
    coords_originales_str = "".join(coords_originales)
    
    # 3. RE-SUBSTITUTION INVERSE PAR POLYBE (Coordonnées originales -> Message clair)
    message_clair = ""
    for i in range(0, n_coords, 2):
        coord_paire = coords_originales_str[i] + coords_originales_str[i+1]
        if coord_paire in coord_vers_lettre_polybe:
            message_clair += coord_vers_lettre_polybe[coord_paire]
        else:
            message_clair += '?' 
            
    details = {
        'Chiffre_filtre': chiffre,
        'Période': periode,
        'N_coords': n_coords,
        'Coords_chiffre_str': coords_chiffre_str,
        'Lignes_concatenees': lignes_concatenees,
        'Colonnes_concatenees': colonnes_concatenees,
        'Coords_originales_str': coords_originales_str,
        'Grille_Polybe': "Personnalisée" if cle_polybe_raw else "Standard"
    }
            
    return message_clair, details
    
# --- FIN DES FONCTIONS DE CHIFFREMENT ---


# --- VARIABLES GLOBALES DE L'INTERFACE ---
entree_message = None
sortie_message = None
mode_var = None
decalage_var = None 
cle_polybe_var = None
type_polybe_var = None 
cle_vigenere_var = None 
cle_vernam_var = None 
cle_hill_var = None 
periode_delastelle_var = None 
cle_polybe_delastelle_var = None 
type_polybe_delastelle_var = None 
affichage_roue_cesar = None 
affichage_grille_polybe = None 
affichage_tableau_atbash = None 
affichage_tableau_atbah = None 
affichage_tableau_albam = None 
affichage_matrice_vigenere = None 
affichage_tableau_vernam = None 
affichage_matrice_hill = None 
affichage_tableau_delastelle = None 
label_cle_polybe_widget = None
entree_cle_polybe_widget = None
label_cle_polybe_delastelle_widget = None 
entree_cle_polybe_delastelle_widget = None 


# --- FONCTIONS DE MASQUAGE DYNAMIQUE ---
def masquer_roue_cesar():
    global affichage_roue_cesar
    if affichage_roue_cesar and affichage_roue_cesar.winfo_exists():
        affichage_roue_cesar.destroy()
def masquer_grille_polybe():
    global affichage_grille_polybe
    if affichage_grille_polybe and affichage_grille_polybe.winfo_exists():
        affichage_grille_polybe.destroy()
def masquer_tableau_atbash():
    global affichage_tableau_atbash
    if affichage_tableau_atbash and affichage_tableau_atbash.winfo_exists():
        affichage_tableau_atbash.destroy()
def masquer_tableau_atbah():
    global affichage_tableau_atbah
    if affichage_tableau_atbah and affichage_tableau_atbah.winfo_exists():
        affichage_tableau_atbah.destroy()
def masquer_tableau_albam():
    global affichage_tableau_albam
    if affichage_tableau_albam and affichage_tableau_albam.winfo_exists():
        affichage_tableau_albam.destroy()
def masquer_matrice_vigenere():
    global affichage_matrice_vigenere
    if affichage_matrice_vigenere and affichage_matrice_vigenere.winfo_exists():
        affichage_matrice_vigenere.destroy()
def masquer_tableau_vernam(): 
    global affichage_tableau_vernam
    if affichage_tableau_vernam and affichage_tableau_vernam.winfo_exists():
        affichage_tableau_vernam.destroy()
def masquer_matrice_hill(): 
    global affichage_matrice_hill
    if affichage_matrice_hill and affichage_matrice_hill.winfo_exists():
        affichage_matrice_hill.destroy()
def masquer_tableau_delastelle(): 
    global affichage_tableau_delastelle
    if affichage_tableau_delastelle and affichage_tableau_delastelle.winfo_exists():
        affichage_tableau_delastelle.destroy()
        
# --- FONCTIONS D'AFFICHAGE ---

# [Fonctions d'affichage existantes (afficher_roue_cesar, afficher_grille_polybe, etc.)]

def afficher_roue_cesar(parent_frame, decalage):
    global affichage_roue_cesar
    if affichage_roue_cesar and affichage_roue_cesar.winfo_exists(): affichage_roue_cesar.destroy()
    affichage_roue_cesar = ttk.Frame(parent_frame, style='Blue.TFrame', relief=tk.GROOVE, borderwidth=2)
    affichage_roue_cesar.grid(row=8, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
    for i in range(ALPHABET_SIZE + 1): affichage_roue_cesar.grid_columnconfigure(i, weight=1) 
    ttk.Label(affichage_roue_cesar, text=f"ROUE DE CÉSAR (Décalage: {decalage})", style='Blue.TLabel', font=('Arial', 8, 'bold')).grid(row=0, column=0, columnspan=ALPHABET_SIZE + 1, pady=3)
    alphabet_clair = string.ascii_uppercase
    alphabet_chiffre = chiffrer_cesar(alphabet_clair, decalage)
    ttk.Label(affichage_roue_cesar, text="CLAIRE :", style='Blue.TLabel', anchor='e', font=('Arial', 7)).grid(row=1, column=0, sticky='e', padx=5)
    for i, char in enumerate(alphabet_clair): ttk.Label(affichage_roue_cesar, text=char, anchor='center', font=('Arial', 7)).grid(row=1, column=i + 1, padx=1, pady=1, sticky='ew')
    ttk.Label(affichage_roue_cesar, text="CHIFFRÉ :", style='Blue.TLabel', anchor='e', font=('Arial', 7)).grid(row=2, column=0, sticky='e', padx=5)
    for i, char in enumerate(alphabet_chiffre): ttk.Label(affichage_roue_cesar, text=char, anchor='center', foreground='red', font=('Arial', 7)).grid(row=2, column=i + 1, padx=1, pady=1, sticky='ew')

def afficher_grille_polybe(parent_frame):
    global affichage_grille_polybe, matrice_polybe
    if affichage_grille_polybe and affichage_grille_polybe.winfo_exists(): affichage_grille_polybe.destroy()
    affichage_grille_polybe = ttk.Frame(parent_frame, style='Blue.TFrame', relief=tk.GROOVE, borderwidth=2)
    affichage_grille_polybe.grid(row=5, column=0, columnspan=2, padx=10, pady=5, sticky='ew') 
    ttk.Label(affichage_grille_polybe, text="GRILLE DE POLYBE (5x5, V/W confondus)", style='Blue.TLabel', font=('Arial', 8, 'bold')).grid(row=0, column=0, columnspan=6, pady=3)
    for i in range(6):
        affichage_grille_polybe.grid_columnconfigure(i, weight=1) 
        for j in range(6):
            valeur = matrice_polybe[i, j]
            if i == 0 or j == 0:
                foreground = 'blue'
                font = ('Arial', 7, 'bold')
                relief_style = 'flat'
            else:
                foreground = 'black'
                font = ('Arial', 7)
                relief_style = 'solid'
            label = ttk.Label(affichage_grille_polybe, text=valeur, foreground=foreground, font=font, borderwidth=1, relief=relief_style, anchor='center')
            label.grid(row=i, column=j, padx=0, pady=0, sticky='nsew', ipady=1) 

def afficher_tableau_atbash(parent_frame):
    global affichage_tableau_atbash
    if affichage_tableau_atbash and affichage_tableau_atbash.winfo_exists(): affichage_tableau_atbash.destroy()
    affichage_tableau_atbash = ttk.Frame(parent_frame, style='Blue.TFrame', relief=tk.GROOVE, borderwidth=2)
    affichage_tableau_atbash.grid(row=5, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
    for i in range(ALPHABET_SIZE + 1): affichage_tableau_atbash.grid_columnconfigure(i, weight=1) 
    ttk.Label(affichage_tableau_atbash, text="TABLEAU DE SUBSTITUTION ATBASH (Inverse)", style='Blue.TLabel', font=('Arial', 8, 'bold')).grid(row=0, column=0, columnspan=ALPHABET_SIZE + 1, pady=3)
    alphabet_clair = string.ascii_uppercase
    alphabet_chiffre = chiffrer_atbash(alphabet_clair)
    ttk.Label(affichage_tableau_atbash, text="CLAIRE :", style='Blue.TLabel', anchor='e', font=('Arial', 7)).grid(row=1, column=0, sticky='e', padx=5)
    for i, char in enumerate(alphabet_clair): ttk.Label(affichage_tableau_atbash, text=char, anchor='center', font=('Arial', 7)).grid(row=1, column=i + 1, padx=1, pady=1, sticky='ew')
    ttk.Label(affichage_tableau_atbash, text="CHIFFRÉ :", style='Blue.TLabel', anchor='e', font=('Arial', 7)).grid(row=2, column=0, sticky='e', padx=5)
    for i, char in enumerate(alphabet_chiffre): ttk.Label(affichage_tableau_atbash, text=char, anchor='center', foreground='red', font=('Arial', 7)).grid(row=2, column=i + 1, padx=1, pady=1, sticky='ew')

def afficher_tableau_atbah_methode(parent_frame):
    global affichage_tableau_atbah
    if affichage_tableau_atbah and affichage_tableau_atbah.winfo_exists(): affichage_tableau_atbah.destroy()
    affichage_tableau_atbah = ttk.Frame(parent_frame, style='Blue.TFrame', relief=tk.GROOVE, borderwidth=2)
    affichage_tableau_atbah.grid(row=5, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
    for i in range(ALPHABET_SIZE + 1): affichage_tableau_atbah.grid_columnconfigure(i, weight=1) 
    ttk.Label(affichage_tableau_atbah, text="TABLEAU DE SUBSTITUTION ATBAH (Personnalisé)", style='Blue.TLabel', font=('Arial', 8, 'bold')).grid(row=0, column=0, columnspan=ALPHABET_SIZE + 1, pady=3)
    alphabet_clair = string.ascii_uppercase
    alphabet_chiffre = chiffrer_atbah(alphabet_clair)
    ttk.Label(affichage_tableau_atbah, text="CLAIRE :", style='Blue.TLabel', anchor='e', font=('Arial', 7)).grid(row=1, column=0, sticky='e', padx=5)
    for i, char in enumerate(alphabet_clair): ttk.Label(affichage_tableau_atbah, text=char, anchor='center', font=('Arial', 7)).grid(row=1, column=i + 1, padx=1, pady=1, sticky='ew')
    ttk.Label(affichage_tableau_atbah, text="CHIFFRÉ :", style='Blue.TLabel', anchor='e', font=('Arial', 7)).grid(row=2, column=0, sticky='e', padx=5)
    for i, char in enumerate(alphabet_chiffre): ttk.Label(affichage_tableau_atbah, text=char, anchor='center', foreground='red', font=('Arial', 7)).grid(row=2, column=i + 1, padx=1, pady=1, sticky='ew')

def afficher_tableau_albam_methode(parent_frame):
    global affichage_tableau_albam
    if affichage_tableau_albam and affichage_tableau_albam.winfo_exists(): affichage_tableau_albam.destroy()
    affichage_tableau_albam = ttk.Frame(parent_frame, style='Blue.TFrame', relief=tk.GROOVE, borderwidth=2)
    affichage_tableau_albam.grid(row=5, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
    for i in range(ALPHABET_SIZE + 1): affichage_tableau_albam.grid_columnconfigure(i, weight=1) 
    ttk.Label(affichage_tableau_albam, text="TABLEAU DE SUBSTITUTION ALBAM (A/N/B/O...)", style='Blue.TLabel', font=('Arial', 8, 'bold')).grid(row=0, column=0, columnspan=ALPHABET_SIZE + 1, pady=3)
    alphabet_standard = string.ascii_uppercase
    alphabet_chiffre = chiffrer_albam_corrige(alphabet_standard)
    ttk.Label(affichage_tableau_albam, text="CLAIRE :", style='Blue.TLabel', anchor='e', font=('Arial', 7)).grid(row=1, column=0, sticky='e', padx=5)
    for i, char in enumerate(alphabet_standard): ttk.Label(affichage_tableau_albam, text=char, anchor='center', font=('Arial', 7)).grid(row=1, column=i + 1, padx=1, pady=1, sticky='ew')
    ttk.Label(affichage_tableau_albam, text="CHIFFRÉ :", style='Blue.TLabel', anchor='e', font=('Arial', 7)).grid(row=2, column=0, sticky='e', padx=5)
    for i, char in enumerate(alphabet_chiffre): ttk.Label(affichage_tableau_albam, text=char, anchor='center', foreground='red', font=('Arial', 7)).grid(row=2, column=i + 1, padx=1, pady=1, sticky='ew')

def afficher_matrice_vigenere(parent_frame):
    global affichage_matrice_vigenere
    if affichage_matrice_vigenere and affichage_matrice_vigenere.winfo_exists(): affichage_matrice_vigenere.destroy()
    affichage_matrice_vigenere = ttk.Frame(parent_frame, style='Blue.TFrame', relief=tk.GROOVE, borderwidth=2)
    affichage_matrice_vigenere.grid(row=8, column=0, columnspan=2, padx=10, pady=5, sticky='ew') 
    ttk.Label(affichage_matrice_vigenere, text="MATRICE DE VIGENÈRE", style='Blue.TLabel', font=('Arial', 8, 'bold')).pack(pady=3)
    frame_text_scroll = ttk.Frame(affichage_matrice_vigenere)
    frame_text_scroll.pack(fill='both', expand=True, padx=5, pady=5)
    matrice_text = tk.Text(frame_text_scroll, height=10, width=55, font=('Consolas', 7), wrap='none') 
    matrice_text.grid(row=0, column=0, sticky='nsew')
    vsb = ttk.Scrollbar(frame_text_scroll, orient="vertical", command=matrice_text.yview)
    vsb.grid(row=0, column=1, sticky='ns')
    matrice_text.config(yscrollcommand=vsb.set)
    hsb = ttk.Scrollbar(frame_text_scroll, orient="horizontal", command=matrice_text.xview)
    hsb.grid(row=1, column=0, sticky='ew')
    matrice_text.config(xscrollcommand=hsb.set)
    frame_text_scroll.grid_rowconfigure(0, weight=1)
    frame_text_scroll.grid_columnconfigure(0, weight=1)
    matrice_str = ""
    for i, row in enumerate(matrix_vigenere):
        if i == 0:
            matrice_str += "    " + " ".join(row[1:]) + "\n"
            matrice_str += "--- " + "---"*ALPHABET_SIZE + "\n"
        else:
            matrice_str += f"{row[0]} | " + " ".join(row[1:]) + "\n"
    matrice_text.insert(tk.END, matrice_str)
    matrice_text.config(state='disabled')

def afficher_tableau_vernam(parent_frame):
    global affichage_tableau_vernam
    
    masquer_roue_cesar() 
    masquer_grille_polybe()
    masquer_tableau_atbash()
    masquer_tableau_atbah()
    masquer_tableau_albam()
    masquer_matrice_vigenere()
    masquer_matrice_hill()
    masquer_tableau_delastelle()
    
    if affichage_tableau_vernam and affichage_tableau_vernam.winfo_exists(): 
        affichage_tableau_vernam.destroy()
        
    affichage_tableau_vernam = ttk.Frame(parent_frame, style='Blue.TFrame', relief=tk.GROOVE, borderwidth=2)
    affichage_tableau_vernam.grid(row=7, column=0, columnspan=2, padx=10, pady=5, sticky='ew') 
    
    ttk.Label(affichage_tableau_vernam, text="TABLEAU DE POSITION VERNAM (Addition Modulo 26)", style='Blue.TLabel', font=('Arial', 8, 'bold')).grid(row=0, column=0, columnspan=ALPHABET_SIZE + 1, pady=3)

    alphabet_clair = string.ascii_uppercase
    ttk.Label(affichage_tableau_vernam, text="Lettre :", style='Blue.TLabel', anchor='e', font=('Arial', 7, 'bold')).grid(row=1, column=0, sticky='e', padx=5)
    for i, char in enumerate(alphabet_clair): 
        ttk.Label(affichage_tableau_vernam, text=char, anchor='center', font=('Arial', 7, 'bold')).grid(row=1, column=i + 1, padx=1, pady=1, sticky='ew')

    ttk.Label(affichage_tableau_vernam, text="Position (0-25) :", style='Blue.TLabel', anchor='e', font=('Arial', 7, 'bold')).grid(row=2, column=0, sticky='e', padx=5)
    for i in range(ALPHABET_SIZE): 
        pos_str = f"{i:02d}"
        ttk.Label(affichage_tableau_vernam, text=pos_str, anchor='center', foreground='red', font=('Arial', 7)).grid(row=2, column=i + 1, padx=1, pady=1, sticky='ew')
        
    for i in range(ALPHABET_SIZE + 1): affichage_tableau_vernam.grid_columnconfigure(i, weight=1)

def afficher_matrice_hill(parent_frame, matrix, title): 
    global affichage_matrice_hill
    if affichage_matrice_hill and affichage_matrice_hill.winfo_exists(): affichage_matrice_hill.destroy()
    
    affichage_matrice_hill = ttk.Frame(parent_frame, style='Blue.TFrame', relief=tk.GROOVE, borderwidth=2)
    affichage_matrice_hill.grid(row=7, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
    
    ttk.Label(affichage_matrice_hill, text=title, style='Blue.TLabel', font=('Arial', 8, 'bold')).pack(pady=3)
    
    frame_text_scroll = ttk.Frame(affichage_matrice_hill)
    frame_text_scroll.pack(fill='both', expand=True, padx=5, pady=5)
    matrice_text = tk.Text(frame_text_scroll, height=len(matrix) + 1, width=40, font=('Consolas', 9), wrap='none')
    matrice_text.grid(row=0, column=0, sticky='nsew')
    
    vsb = ttk.Scrollbar(frame_text_scroll, orient="vertical", command=matrice_text.yview)
    vsb.grid(row=0, column=1, sticky='ns')
    matrice_text.config(yscrollcommand=vsb.set)
    
    hsb = ttk.Scrollbar(frame_text_scroll, orient="horizontal", command=matrice_text.xview)
    hsb.grid(row=1, column=0, sticky='ew')
    matrice_text.config(xscrollcommand=hsb.set)
    
    frame_text_scroll.grid_rowconfigure(0, weight=1)
    frame_text_scroll.grid_columnconfigure(0, weight=1)
    
    matrice_str = ""
    for row in matrix:
        matrice_str += " ".join(f"{x:2d}" for x in row) + "\n"
        
    matrice_text.insert(tk.END, matrice_str)
    matrice_text.config(state='disabled')
    
# NOUVEAU: Affichage Détaillé de Delastelle
def afficher_tableau_delastelle(parent_frame, details, mode):
    global affichage_tableau_delastelle
    if affichage_tableau_delastelle and affichage_tableau_delastelle.winfo_exists(): affichage_tableau_delastelle.destroy()
    
    affichage_tableau_delastelle = ttk.Frame(parent_frame, style='Blue.TFrame', relief=tk.GROOVE, borderwidth=2)
    affichage_tableau_delastelle.grid(row=7, column=0, columnspan=2, padx=10, pady=5, sticky='ew')
    
    ttk.Label(affichage_tableau_delastelle, text=f"DÉTAILS DU CHIFFREMENT DE DELASTELLE ({mode})", style='Blue.TLabel', font=('Arial', 8, 'bold')).pack(pady=3)
    
    frame_contenu = ttk.Frame(affichage_tableau_delastelle, style='Blue.TFrame')
    frame_contenu.pack(fill='both', expand=True, padx=5, pady=5)
    
    periode = details['Période']
    n_coords = details['N_coords']
    n_blocs = n_coords // (periode * 2) 
    
    # Configuration de la police pour les cellules
    font_cell = ('Consolas', 9)
    font_header = ('Consolas', 9, 'bold')
    
    # 1. EN-TÊTE des Blocs
    row_num = 0
    ttk.Label(frame_contenu, text="Bloc:", font=font_header, anchor='w').grid(row=row_num, column=0, padx=5, pady=2, sticky='ew')
    for i in range(n_blocs):
        ttk.Label(frame_contenu, text=f"Bloc {i+1}", font=font_header, anchor='center', background='lightblue', borderwidth=1, relief='solid').grid(row=row_num, column=i+1, columnspan=periode*2, padx=0, pady=2, sticky='ew')
        
    row_num += 1
    
    # 2. LABELS DE L'Étape 1 (Substitution) et Étape 3 (Résultat)
    if mode == "Chiffrer":
        label_in = "Message Clair:"
        label_coords_out = "Coordonnées Chiffrées (Final):"
        seq_in = details['Message_filtre']
        seq_out = "".join(details['Coords_concatenees']) # Séquence à transposer
    else:
        label_in = "Texte Chiffré:"
        label_coords_out = "Coordonnées Claires (Final):"
        seq_in = details['Chiffre_filtre']
        seq_out = details['Coords_originales_str'] # Séquence déconcaténée
        
    
    # 3. Ligne du Message Clair/Chiffré initial (Étape 1)
    ttk.Label(frame_contenu, text=label_in, font=font_header, anchor='w').grid(row=row_num, column=0, padx=5, pady=2, sticky='ew')
    for i, char in enumerate(seq_in):
        col_span = 2 if mode == "Chiffrer" else 2 # 2 chiffres coordonnée par lettre
        ttk.Label(frame_contenu, text=char, font=font_cell, anchor='center', background='#FFFFAA', borderwidth=1, relief='solid').grid(row=row_num, column=(i*2)+1, columnspan=col_span, padx=0, pady=0, sticky='ew')
    row_num += 1

    # 4. Lignes des Coordonnées (Étape 1 - Lignes et Colonnes)
    
    if mode == "Chiffrer":
        lignes = details['Lignes']
        colonnes = details['Colonnes']
        
        ttk.Label(frame_contenu, text="Coords Lignes:", font=font_header, anchor='w').grid(row=row_num, column=0, padx=5, pady=0, sticky='ew')
        for i, coord in enumerate(lignes):
            ttk.Label(frame_contenu, text=coord, font=font_cell, anchor='center', background='#D0F0FF', borderwidth=1, relief='solid').grid(row=row_num, column=(i*2)+1, padx=0, pady=0, sticky='ew')
        row_num += 1
        
        ttk.Label(frame_contenu, text="Coords Colonnes:", font=font_header, anchor='w').grid(row=row_num, column=0, padx=5, pady=0, sticky='ew')
        for i, coord in enumerate(colonnes):
            ttk.Label(frame_contenu, text=coord, font=font_cell, anchor='center', background='#D0F0FF', borderwidth=1, relief='solid').grid(row=row_num, column=(i*2)+2, padx=0, pady=0, sticky='ew')
        row_num += 1
        
        coords_a_afficher = details['Coords_concatenees']
        
    else: # Déchiffrement
        lignes_concatenees = details['Lignes_concatenees']
        colonnes_concatenees = details['Colonnes_concatenees']
        
        ttk.Label(frame_contenu, text="Coords Chiff. (Haut):", font=font_header, anchor='w').grid(row=row_num, column=0, padx=5, pady=0, sticky='ew')
        for i, coord in enumerate(lignes_concatenees):
            col_start = (i // periode) * (periode * 2) + 1 + (i % periode)
            ttk.Label(frame_contenu, text=coord, font=font_cell, anchor='center', background='#D0F0FF', borderwidth=1, relief='solid').grid(row=row_num, column=col_start, padx=0, pady=0, sticky='ew')
        row_num += 1
        
        ttk.Label(frame_contenu, text="Coords Chiff. (Bas):", font=font_header, anchor='w').grid(row=row_num, column=0, padx=5, pady=0, sticky='ew')
        for i, coord in enumerate(colonnes_concatenees):
            col_start = (i // periode) * (periode * 2) + 1 + (i % periode)
            ttk.Label(frame_contenu, text=coord, font=font_cell, anchor='center', background='#D0F0FF', borderwidth=1, relief='solid').grid(row=row_num, column=col_start + periode, padx=0, pady=0, sticky='ew')
        row_num += 1
        
        coords_a_afficher = list(details['Coords_chiffre_str'])

    # Ligne vide pour la séparation visuelle
    row_num += 1

    # 5. Ligne de Transposition (Lecture par Période) / Inverse
    
    if mode == "Chiffrer":
        label_transposition = f"Séquence de {n_coords} chiffres (Lecture par période {periode}):"
        # Affichage des coordonnées concaténées, divisées par 2*periode
        coords_divisees = [" ".join(coords_a_afficher[i:i + periode*2]) for i in range(0, n_coords, periode*2)]
        
    else: # Déchiffrement
        label_transposition = f"Séquence de {n_coords} chiffres (Division par 2 x Période {periode}):"
        # Affichage des coordonnées chiffrées (transposées), divisées par 2*periode
        coords_divisees = [" ".join(coords_a_afficher[i:i + periode*2]) for i in range(0, n_coords, periode*2)]
        
    ttk.Label(frame_contenu, text=label_transposition, font=font_header, anchor='w').grid(row=row_num, column=0, padx=5, pady=2, sticky='ew')
    
    for i, bloc_coords in enumerate(coords_divisees):
        ttk.Label(frame_contenu, text=bloc_coords, font=font_cell, anchor='center', background='#FFD0D0', borderwidth=1, relief='solid').grid(row=row_num, column=i+1, columnspan=periode*2, padx=0, pady=2, sticky='ew')
        
    row_num += 1
    
    # 6. Ligne du résultat final (Coordonnées à re-substituer)
    
    if mode == "Chiffrer":
        label_final_coords = "Coords Chiffrées (Paires) pour R-Subst. :"
        coords_resultat = details['Coords_concatenees']
    else:
        label_final_coords = "Coords Claires (Paires) pour R-Subst. :"
        coords_resultat = list(details['Coords_originales_str'])
        
    ttk.Label(frame_contenu, text=label_final_coords, font=font_header, anchor='w').grid(row=row_num, column=0, padx=5, pady=2, sticky='ew')
    
    for i in range(n_coords // 2):
        paire = coords_resultat[i*2] + coords_resultat[i*2+1]
        ttk.Label(frame_contenu, text=paire, font=font_cell, anchor='center', background='#FFFFAA', borderwidth=1, relief='solid').grid(row=row_num, column=(i*2)+1, columnspan=2, padx=0, pady=0, sticky='ew')
        
    row_num += 1
    
    # 7. Ligne du résultat final (Lettres)
    if mode == "Chiffrer":
        label_final = "Texte Chiffré Final (R-Subst.):"
        resultat = sortie_message.get("1.0", tk.END).strip().split('\n')[-1] # Récupère le dernier résultat
    else:
        label_final = "Message Clair Final (R-Subst.):"
        resultat = sortie_message.get("1.0", tk.END).strip().split('\n')[-1] # Récupère le dernier résultat

    ttk.Label(frame_contenu, text=label_final, font=font_header, anchor='w').grid(row=row_num, column=0, padx=5, pady=2, sticky='ew')
    
    for i, char in enumerate(resultat):
        ttk.Label(frame_contenu, text=char, font=font_cell, anchor='center', background='#D0FFD0', borderwidth=1, relief='solid').grid(row=row_num, column=(i*2)+1, columnspan=2, padx=0, pady=0, sticky='ew')
        
    # Mise à jour des colonnes pour qu'elles prennent l'espace
    for i in range(n_coords + 1):
        frame_contenu.grid_columnconfigure(i, weight=1)

# [Reste des exécuteurs]
# ... (Les autres exécuteurs restent inchangés) ...

def executer_cesar():
    global entree_message, sortie_message, mode_var, decalage_var
    message = entree_message.get("1.0", tk.END).strip()
    mode = mode_var.get()
    try:
        decalage = int(decalage_var.get())
    except ValueError:
        decalage = 0
    if mode == "Chiffrer":
        resultat = chiffrer_cesar(message, decalage)
    elif mode == "Déchiffrer":
        resultat = dechiffrer_cesar(message, decalage)
    else:
        resultat = "Erreur: mode non sélectionné"
    sortie_message.config(state='normal')
    sortie_message.delete("1.0", tk.END)
    sortie_message.insert(tk.END, resultat)
    sortie_message.config(state='disabled')
    masquer_tableau_vernam() 
    masquer_matrice_hill() 
    masquer_tableau_delastelle()
    parent_frame = sortie_message.master.master.master 
    afficher_roue_cesar(parent_frame, decalage)

def executer_polybe():
    global entree_message, sortie_message, mode_var, cle_polybe_var, type_polybe_var
    message_raw = entree_message.get("1.0", tk.END).strip()
    mode = mode_var.get()
    if type_polybe_var.get() == "Personnalisé (Avec Clé)":
        generer_grille_polybe(cle_polybe_var.get())
    else:
        generer_grille_polybe("")
    if mode == "Chiffrer":
        resultat = chiffrer_polybe(message_raw)
    elif mode == "Déchiffrer":
        resultat = dechiffrer_polybe(message_raw)
    else:
        resultat = "Erreur: mode non sélectionné"
    sortie_message.config(state='normal')
    sortie_message.delete("1.0", tk.END)
    sortie_message.insert(tk.END, resultat)
    sortie_message.config(state='disabled')
    masquer_tableau_vernam() 
    masquer_matrice_hill() 
    masquer_tableau_delastelle()
    parent_frame = sortie_message.master.master.master 
    afficher_grille_polybe(parent_frame)

def executer_atbash():
    global entree_message, sortie_message, mode_var
    message = entree_message.get("1.0", tk.END).strip()
    mode = mode_var.get()
    if mode == "Chiffrer" or mode == "Déchiffrer":
        resultat = chiffrer_atbash(message) 
    else:
        resultat = "Erreur : mode non sélectionné"
    sortie_message.config(state='normal')
    sortie_message.delete("1.0", tk.END)
    sortie_message.insert(tk.END, resultat)
    sortie_message.config(state='disabled')
    masquer_tableau_vernam() 
    masquer_matrice_hill() 
    masquer_tableau_delastelle()
    parent_frame = sortie_message.master.master.master 
    afficher_tableau_atbash(parent_frame)

def executer_atbah_methode():
    global entree_message, sortie_message, mode_var
    message = entree_message.get("1.0", tk.END).strip()
    mode = mode_var.get()
    if mode == "Chiffrer":
        resultat = chiffrer_atbah(message) 
    elif mode == "Déchiffrer":
        resultat = dechiffrer_atbah(message)
    else:
        resultat = "Erreur : mode non sélectionné"
    sortie_message.config(state='normal')
    sortie_message.delete("1.0", tk.END)
    sortie_message.insert(tk.END, resultat)
    sortie_message.config(state='disabled')
    masquer_tableau_vernam() 
    masquer_matrice_hill() 
    masquer_tableau_delastelle()
    parent_frame = sortie_message.master.master.master 
    afficher_tableau_atbah_methode(parent_frame)

def executer_albam():
    global entree_message, sortie_message, mode_var
    message = entree_message.get("1.0", tk.END).strip()
    mode = mode_var.get()
    if mode == "Chiffrer" or mode == "Déchiffrer":
        resultat = chiffrer_albam_corrige(message) 
        parent_frame = sortie_message.master.master.master 
        afficher_tableau_albam_methode(parent_frame)
    else:
        resultat = "Erreur : mode non sélectionné"
    sortie_message.config(state='normal')
    sortie_message.delete("1.0", tk.END)
    sortie_message.insert(tk.END, resultat)
    sortie_message.config(state='disabled')
    masquer_tableau_vernam()
    masquer_matrice_hill() 
    masquer_tableau_delastelle()

def executer_vigenere():
    global entree_message, sortie_message, mode_var, cle_vigenere_var, affichage_matrice_vigenere
    message_raw = entree_message.get("1.0", tk.END).strip()
    key_raw = cle_vigenere_var.get().strip()
    mode = mode_var.get()
    if not message_raw or not key_raw:
        messagebox.showwarning("Attention", "Veuillez entrer un message et une clé pour Vigenère.")
        sortie_message.config(state='normal')
        sortie_message.delete("1.0", tk.END)
        sortie_message.insert(tk.END, "Erreur: Message ou clé manquante.")
        sortie_message.config(state='disabled')
        masquer_tableau_vernam() 
        masquer_matrice_hill() 
        masquer_tableau_delastelle()
        return
    try:
        if mode == "Chiffrer":
            resultat = chiffrer_vigenere(message_raw, key_raw)
            resultat_type = "Chiffré"
        elif mode == "Déchiffrer":
            resultat = dechiffrer_vigenere(message_raw, key_raw)
            resultat_type = "Déchiffré"
        else:
            resultat = "Erreur"
            resultat_type = "Erreur"
        sortie_message.config(state='normal')
        sortie_message.delete("1.0", tk.END)
        message_filtré = keep_letters_only(message_raw)
        key_filtrée = keep_letters_only(key_raw)
        key_alignée = repeat_key_to_length(key_filtrée, len(message_filtré))
        sortie_message.insert(tk.END, f"--- Résultat Vigenère ({mode}) ---\n")
        sortie_message.insert(tk.END, f"Message/Chiffré utilisé: {message_filtré}\n")
        sortie_message.insert(tk.END, f"Clé alignée : {key_alignée}\n")
        sortie_message.insert(tk.END, f"\nMessage {resultat_type} : {resultat}\n")
        sortie_message.config(state='disabled')
        parent_frame = sortie_message.master.master.master 
        afficher_matrice_vigenere(parent_frame)
        masquer_tableau_vernam() 
        masquer_matrice_hill() 
        masquer_tableau_delastelle()
    except Exception as e:
        sortie_message.config(state='normal')
        sortie_message.delete("1.0", tk.END)
        sortie_message.insert(tk.END, f"Une erreur s'est produite : {e}")
        sortie_message.config(state='disabled')
        masquer_matrice_vigenere()
        masquer_tableau_vernam() 
        masquer_matrice_hill() 
        masquer_tableau_delastelle()

def executer_vernam():
    global entree_message, sortie_message, mode_var, cle_vernam_var
    message_raw = entree_message.get("1.0", tk.END).strip()
    key_raw = cle_vernam_var.get().strip()
    mode = mode_var.get()
    
    if not message_raw or not key_raw:
        messagebox.showwarning("Attention", "Veuillez entrer un message et une clé.")
        return

    message_filtré = keep_letters_only(message_raw)
    key_filtrée = keep_letters_only(key_raw)

    if mode == "Chiffrer":
        resultat = chiffrer_vernam_mod26(message_filtré, key_filtrée)
    elif mode == "Déchiffrer":
        resultat = dechiffrer_vernam_mod26(message_filtré, key_filtrée)
    else:
        resultat = "Erreur: mode non sélectionné"
        
    sortie_message.config(state='normal')
    sortie_message.delete("1.0", tk.END)
    
    longueur_msg = len(message_filtré)
    key_alignée = repeat_key_to_length(key_filtrée, longueur_msg)
    
    sortie_message.insert(tk.END, f"--- Résultat Chiffrement de Vernam ---\n")
    sortie_message.insert(tk.END, f"Message filtré : {message_filtré}\n")
    sortie_message.insert(tk.END, f"Clé utilisée : {key_alignée}\n")
    sortie_message.insert(tk.END, f"\nRésultat : {resultat}\n")
    
    sortie_message.config(state='disabled')
    
    parent_frame = sortie_message.master.master.master 
    afficher_tableau_vernam(parent_frame)
    masquer_matrice_hill() 
    masquer_tableau_delastelle()

def executer_hill():
    global entree_message, sortie_message, mode_var, cle_hill_var
    message_raw = entree_message.get("1.0", tk.END).strip()
    key_raw = cle_hill_var.get().strip()
    mode = mode_var.get()
    
    if not message_raw or not key_raw:
        messagebox.showwarning("Attention", "Veuillez entrer un message et une clé.")
        return
        
    sortie_message.config(state='normal')
    sortie_message.delete("1.0", tk.END)
    masquer_tableau_vernam()
    masquer_tableau_delastelle()
    
    if mode == "Chiffrer":
        resultat, details = chiffrer_hill(message_raw, key_raw)
        
        if details is None:
            sortie_message.insert(tk.END, resultat)
            masquer_matrice_hill()
        else:
            sortie_message.insert(tk.END, f"--- Résultat Chiffrement de Hill ---\n")
            sortie_message.insert(tk.END, f"Taille du bloc (n) : {details['n']}\n")
            sortie_message.insert(tk.END, f"Clé utilisée (padding inclus) : {details['Key_used']}\n")
            sortie_message.insert(tk.END, f"Message traité (padding inclus) : {details['Text_used']}\n")
            sortie_message.insert(tk.END, f"\nTexte chiffré : {resultat}\n")
            
            afficher_matrice_hill(sortie_message.master.master.master, details['Key_matrix'], f"MATRICE CLÉ K ({details['n']}x{details['n']} mod 26)")

    elif mode == "Déchiffrer":
        resultat, details = dechiffrer_hill(message_raw, key_raw)
        
        if details is None:
            sortie_message.insert(tk.END, resultat)
            masquer_matrice_hill()
        else:
            sortie_message.insert(tk.END, f"--- Résultat Déchiffrement de Hill ---\n")
            sortie_message.insert(tk.END, f"Taille du bloc (n) : {details['n']}\n")
            sortie_message.insert(tk.END, f"Clé utilisée (padding inclus) : {details['Key_used']}\n")
            sortie_message.insert(tk.END, f"Texte chiffré traité (padding inclus) : {details['Cipher_used']}\n")
            sortie_message.insert(tk.END, f"\nTexte déchiffré : {resultat}\n")
            
            afficher_matrice_hill(sortie_message.master.master.master, details['Inv_Key_matrix'], f"MATRICE CLÉ INVERSE K⁻¹ ({details['n']}x{details['n']} mod 26)")
            
    else:
        sortie_message.insert(tk.END, "Erreur: mode non sélectionné")
        masquer_matrice_hill()

    sortie_message.config(state='disabled')
    
# EXÉCUTEUR: Delastelle (Mis à Jour)
def executer_delastelle():
    global entree_message, sortie_message, mode_var, periode_delastelle_var, cle_polybe_delastelle_var, type_polybe_delastelle_var
    message_raw = entree_message.get("1.0", tk.END).strip()
    periode_raw = periode_delastelle_var.get().strip()
    mode = mode_var.get()
    
    cle_polybe_raw = cle_polybe_delastelle_var.get().strip() if type_polybe_delastelle_var.get() == "Personnalisée" else ""

    if not message_raw or not periode_raw:
        messagebox.showwarning("Attention", "Veuillez entrer le message et la période.")
        return
        
    sortie_message.config(state='normal')
    sortie_message.delete("1.0", tk.END)
    
    # Masquer les autres affichages complexes
    masquer_tableau_vernam()
    masquer_matrice_hill()
    
    if mode == "Chiffrer":
        resultat, details = chiffrer_delastelle(message_raw, periode_raw, cle_polybe_raw)
        mode_text = "Chiffrer"
    elif mode == "Déchiffrer":
        resultat, details = dechiffrer_delastelle(message_raw, periode_raw, cle_polybe_raw)
        mode_text = "Déchiffrer"
    else:
        resultat = "Erreur: mode non sélectionné"
        details = None
        
    if details is None:
        sortie_message.insert(tk.END, resultat)
        masquer_tableau_delastelle()
    else:
        sortie_message.insert(tk.END, f"--- Résultat Chiffrement Bifide de Delastelle ({mode_text}) ---\n")
        sortie_message.insert(tk.END, f"Période utilisée : {details['Période']} | Grille Polybe : {details['Grille_Polybe']}\n")
        
        # Afficher la grille de Polybe utilisée
        parent_frame = sortie_message.master.master.master 
        afficher_grille_polybe(parent_frame)
        
        # Affichage des détails du calcul (étape principale demandée)
        afficher_tableau_delastelle(parent_frame, details, mode_text)
        
        # Le résultat final est affiché en bas des détails
        # sortie_message.insert(tk.END, f"\nRésultat : {resultat}\n")

    sortie_message.config(state='disabled')
    

# --- CONSTRUCTEURS D'INTERFACE (WIDGETS) ---

def _creer_zone_texte(main_container, label_text, grid_row, is_output=False, height=5):
    """Crée une zone de texte avec son label et sa scrollbar."""
    ttk.Label(main_container, text=label_text, style='Blue.TLabel').grid(row=grid_row, column=0, columnspan=2, sticky='w', pady=5)
    frame = ttk.Frame(main_container, style='Blue.TFrame') 
    frame.grid(row=grid_row + 1, column=0, columnspan=2, padx=5, pady=5, sticky='nsew')
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(0, weight=1)
    state = 'disabled' if is_output else 'normal'
    texte_widget = tk.Text(frame, height=height, width=60, state=state) 
    texte_widget.grid(row=0, column=0, sticky='nsew')
    scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=texte_widget.yview)
    scrollbar.grid(row=0, column=1, sticky='ns')
    texte_widget.config(yscrollcommand=scrollbar.set)
    return texte_widget

def toggle_cle_polybe(*args):
    global type_polybe_var, affichage_grille_polybe, entree_cle_polybe_widget, label_cle_polybe_widget
    masquer_grille_polybe() 
    if type_polybe_var.get() == "Personnalisé (Avec Clé)":
        label_cle_polybe_widget.pack(side=tk.LEFT, padx=5)
        entree_cle_polybe_widget.pack(side=tk.LEFT, padx=5)
    else: 
        entree_cle_polybe_widget.pack_forget()
        label_cle_polybe_widget.pack_forget()

def toggle_cle_polybe_delastelle(*args): 
    global type_polybe_delastelle_var, entree_cle_polybe_delastelle_widget, label_cle_polybe_delastelle_widget
    if type_polybe_delastelle_var.get() == "Personnalisée":
        label_cle_polybe_delastelle_widget.pack(side=tk.LEFT, padx=5)
        entree_cle_polybe_delastelle_widget.pack(side=tk.LEFT, padx=5)
    else: 
        entree_cle_polybe_delastelle_widget.pack_forget()
        label_cle_polybe_delastelle_widget.pack_forget()


def afficher_widgets_cesar(parent_frame):
    global entree_message, sortie_message, mode_var, decalage_var, affichage_roue_cesar
    for widget in parent_frame.winfo_children(): widget.destroy()
    parent_frame.grid_columnconfigure(0, weight=1)
    parent_frame.grid_columnconfigure(1, weight=1)
    parent_frame.grid_rowconfigure(7, weight=1) 
    mode_var = tk.StringVar()
    decalage_var = tk.StringVar(value="3")
    entree_message = _creer_zone_texte(parent_frame, "Message :", grid_row=0, height=5)
    ttk.Label(parent_frame, text="Clé de Décalage :", style='Blue.TLabel').grid(row=2, column=0, sticky='e', pady=5, padx=5)
    entree_decalage = ttk.Entry(parent_frame, textvariable=decalage_var, width=10)
    entree_decalage.grid(row=2, column=1, sticky='w', pady=5, padx=5)
    mode_selection = ttk.Combobox(parent_frame, values=["Chiffrer", "Déchiffrer"], textvariable=mode_var, width=15)
    mode_selection.current(0)
    mode_selection.grid(row=3, column=0, sticky='e', padx=5, pady=10)
    bouton_valider = ttk.Button(parent_frame, text="Exécuter César", command=executer_cesar)
    bouton_valider.grid(row=3, column=1, sticky='w', padx=5, pady=10)
    sortie_message = _creer_zone_texte(parent_frame, "Résultat :", grid_row=4, is_output=True, height=8)
    ttk.Separator(parent_frame, orient=tk.HORIZONTAL).grid(row=6, column=0, columnspan=2, sticky='ew', pady=10)
    affichage_roue_cesar = ttk.Frame(parent_frame, style='Blue.TFrame') 


def afficher_widgets_polybe(parent_frame):
    global entree_message, sortie_message, mode_var, cle_polybe_var, type_polybe_var, entree_cle_polybe_widget, label_cle_polybe_widget, affichage_grille_polybe
    for widget in parent_frame.winfo_children(): widget.destroy()
    parent_frame.grid_columnconfigure(0, weight=1)
    parent_frame.grid_columnconfigure(1, weight=1)
    parent_frame.grid_rowconfigure(7, weight=1) 
    mode_var = tk.StringVar()
    cle_polybe_var = tk.StringVar()
    type_polybe_var = tk.StringVar(value="Standard (Sans Clé)")
    entree_message = _creer_zone_texte(parent_frame, "Message/Code (Polybe) :", grid_row=0, height=5)
    frame_type_cle = ttk.Frame(parent_frame, style='Blue.TFrame')
    frame_type_cle.grid(row=2, column=0, columnspan=2, sticky='w', pady=5, padx=5)
    ttk.Label(frame_type_cle, text="Type de Grille :", style='Blue.TLabel').pack(side=tk.LEFT, padx=5)
    type_cle_selection = ttk.Combobox(frame_type_cle, values=["Standard (Sans Clé)", "Personnalisé (Avec Clé)"], textvariable=type_polybe_var, width=25, state="readonly")
    type_cle_selection.pack(side=tk.LEFT, padx=5)
    label_cle_polybe_widget = ttk.Label(frame_type_cle, text="Mot-Clé :", style='Blue.TLabel')
    entree_cle_polybe_widget = ttk.Entry(frame_type_cle, textvariable=cle_polybe_var, width=20)
    type_polybe_var.trace_add("write", toggle_cle_polybe) 
    frame_bouton_mode = ttk.Frame(parent_frame, style='Blue.TFrame')
    frame_bouton_mode.grid(row=3, column=0, columnspan=2, sticky='ew', padx=5, pady=10)
    mode_selection = ttk.Combobox(frame_bouton_mode, values=["Chiffrer", "Déchiffrer"], textvariable=mode_var, width=15)
    mode_selection.current(0)
    mode_selection.pack(side=tk.LEFT, padx=5, expand=True)
    bouton_valider = ttk.Button(frame_bouton_mode, text="Exécuter Polybe", command=executer_polybe)
    bouton_valider.pack(side=tk.LEFT, padx=5, expand=True)
    ttk.Separator(parent_frame, orient=tk.HORIZONTAL).grid(row=4, column=0, columnspan=2, sticky='ew', pady=10)
    sortie_message = _creer_zone_texte(parent_frame, "Résultat :", grid_row=6, is_output=True, height=8)
    ttk.Separator(parent_frame, orient=tk.HORIZONTAL).grid(row=8, column=0, columnspan=2, sticky='ew', pady=10)
    ttk.Label(parent_frame, text="NOTE: La grille de Polybe utilisée ne contient pas la lettre 'W' (V/W sont confondus).", style='Blue.TLabel').grid(row=9, column=0, columnspan=2, pady=5)
    affichage_grille_polybe = ttk.Frame(parent_frame, style='Blue.TFrame')

def afficher_widgets_atbash(parent_frame):
    global entree_message, sortie_message, mode_var, affichage_tableau_atbash
    for widget in parent_frame.winfo_children(): widget.destroy()
    parent_frame.grid_columnconfigure(0, weight=1)
    parent_frame.grid_columnconfigure(1, weight=1)
    parent_frame.grid_rowconfigure(7, weight=1) 
    mode_var = tk.StringVar() 
    entree_message = _creer_zone_texte(parent_frame, "Message :", grid_row=0, height=5)
    frame_bouton_mode = ttk.Frame(parent_frame, style='Blue.TFrame')
    frame_bouton_mode.grid(row=2, column=0, columnspan=2, sticky='ew', padx=5, pady=10)
    mode_selection = ttk.Combobox(frame_bouton_mode, values=["Chiffrer", "Déchiffrer"], textvariable=mode_var, width=15)
    mode_selection.current(0)
    mode_selection.pack(side=tk.LEFT, padx=5, expand=True)
    bouton_valider = ttk.Button(frame_bouton_mode, text="Exécuter Atbash", command=executer_atbash)
    bouton_valider.pack(side=tk.LEFT, padx=5, expand=True)
    ttk.Separator(parent_frame, orient=tk.HORIZONTAL).grid(row=4, column=0, columnspan=2, sticky='ew', pady=10)
    sortie_message = _creer_zone_texte(parent_frame, "Résultat :", grid_row=6, is_output=True, height=8)
    ttk.Separator(parent_frame, orient=tk.HORIZONTAL).grid(row=8, column=0, columnspan=2, sticky='ew', pady=10)
    affichage_tableau_atbash = ttk.Frame(parent_frame, style='Blue.TFrame') 

def afficher_widgets_atbah_methode(parent_frame):
    global entree_message, sortie_message, mode_var, affichage_tableau_atbah
    for widget in parent_frame.winfo_children(): widget.destroy()
    parent_frame.grid_columnconfigure(0, weight=1)
    parent_frame.grid_columnconfigure(1, weight=1)
    parent_frame.grid_rowconfigure(7, weight=1) 
    mode_var = tk.StringVar() 
    entree_message = _creer_zone_texte(parent_frame, "Message :", grid_row=0, height=5)
    frame_bouton_mode = ttk.Frame(parent_frame, style='Blue.TFrame')
    frame_bouton_mode.grid(row=2, column=0, columnspan=2, sticky='ew', padx=5, pady=10)
    mode_selection = ttk.Combobox(frame_bouton_mode, values=["Chiffrer", "Déchiffrer"], textvariable=mode_var, width=15)
    mode_selection.current(0)
    mode_selection.pack(side=tk.LEFT, padx=5, expand=True)
    bouton_valider = ttk.Button(frame_bouton_mode, text="Exécuter Atbah", command=executer_atbah_methode)
    bouton_valider.pack(side=tk.LEFT, padx=5, expand=True)
    ttk.Separator(parent_frame, orient=tk.HORIZONTAL).grid(row=4, column=0, columnspan=2, sticky='ew', pady=10)
    sortie_message = _creer_zone_texte(parent_frame, "Résultat :", grid_row=6, is_output=True, height=8)
    ttk.Separator(parent_frame, orient=tk.HORIZONTAL).grid(row=8, column=0, columnspan=2, sticky='ew', pady=10)
    affichage_tableau_atbah = ttk.Frame(parent_frame, style='Blue.TFrame')

def afficher_widgets_albam(parent_frame):
    global entree_message, sortie_message, mode_var, affichage_tableau_albam
    for widget in parent_frame.winfo_children(): widget.destroy()
    parent_frame.grid_columnconfigure(0, weight=1)
    parent_frame.grid_columnconfigure(1, weight=1)
    parent_frame.grid_rowconfigure(7, weight=1) 
    mode_var = tk.StringVar() 
    entree_message = _creer_zone_texte(parent_frame, "Message :", grid_row=0, height=5)
    frame_bouton_mode = ttk.Frame(parent_frame, style='Blue.TFrame')
    frame_bouton_mode.grid(row=2, column=0, columnspan=2, sticky='ew', padx=5, pady=10)
    mode_selection = ttk.Combobox(frame_bouton_mode, values=["Chiffrer", "Déchiffrer"], textvariable=mode_var, width=15)
    mode_selection.current(0)
    mode_selection.pack(side=tk.LEFT, padx=5, expand=True)
    bouton_valider = ttk.Button(frame_bouton_mode, text="Exécuter Albam", command=executer_albam)
    bouton_valider.pack(side=tk.LEFT, padx=5, expand=True)
    ttk.Separator(parent_frame, orient=tk.HORIZONTAL).grid(row=4, column=0, columnspan=2, sticky='ew', pady=10)
    sortie_message = _creer_zone_texte(parent_frame, "Résultat :", grid_row=6, is_output=True, height=8)
    ttk.Separator(parent_frame, orient=tk.HORIZONTAL).grid(row=8, column=0, columnspan=2, sticky='ew', pady=10)
    affichage_tableau_albam = ttk.Frame(parent_frame, style='Blue.TFrame')

def afficher_widgets_vigenere(parent_frame):
    global entree_message, sortie_message, mode_var, cle_vigenere_var, affichage_matrice_vigenere
    for widget in parent_frame.winfo_children(): widget.destroy()
    parent_frame.grid_columnconfigure(0, weight=1)
    parent_frame.grid_columnconfigure(1, weight=1)
    parent_frame.grid_rowconfigure(7, weight=1) 
    mode_var = tk.StringVar() 
    cle_vigenere_var = tk.StringVar()
    entree_message = _creer_zone_texte(parent_frame, "Message / Texte Chiffré :", grid_row=0, height=5)
    ttk.Label(parent_frame, text="Clé de Vigenère (Mot-clé) :", style='Blue.TLabel').grid(row=2, column=0, sticky='e', pady=5, padx=5)
    entree_cle = ttk.Entry(parent_frame, textvariable=cle_vigenere_var, width=20)
    entree_cle.grid(row=2, column=1, sticky='w', pady=5, padx=5)
    frame_bouton_mode = ttk.Frame(parent_frame, style='Blue.TFrame')
    frame_bouton_mode.grid(row=3, column=0, columnspan=2, sticky='ew', padx=5, pady=10)
    mode_selection = ttk.Combobox(frame_bouton_mode, values=["Chiffrer", "Déchiffrer"], textvariable=mode_var, width=15)
    mode_selection.current(0)
    mode_selection.pack(side=tk.LEFT, padx=5, expand=True)
    bouton_valider = ttk.Button(frame_bouton_mode, text="Exécuter Vigenère", command=executer_vigenere)
    bouton_valider.pack(side=tk.LEFT, padx=5, expand=True)
    sortie_message = _creer_zone_texte(parent_frame, "Résultat et Détails :", grid_row=4, is_output=True, height=8)
    ttk.Separator(parent_frame, orient=tk.HORIZONTAL).grid(row=6, column=0, columnspan=2, sticky='ew', pady=10)
    affichage_matrice_vigenere = ttk.Frame(parent_frame, style='Blue.TFrame')

def afficher_widgets_vernam(parent_frame):
    global entree_message, sortie_message, mode_var, cle_vernam_var
    for widget in parent_frame.winfo_children(): widget.destroy()
    parent_frame.grid_columnconfigure(0, weight=1)
    parent_frame.grid_columnconfigure(1, weight=1)
    
    mode_var = tk.StringVar() 
    cle_vernam_var = tk.StringVar()
    
    entree_message = _creer_zone_texte(parent_frame, "Message / Texte Chiffré :", grid_row=0, height=5)
    
    ttk.Label(parent_frame, text="Clé de Vernam (Masque/Mot-clé) :", style='Blue.TLabel').grid(row=2, column=0, sticky='e', pady=5, padx=5)
    entree_cle = ttk.Entry(parent_frame, textvariable=cle_vernam_var, width=20)
    entree_cle.grid(row=2, column=1, sticky='w', pady=5, padx=5)
    
    frame_bouton_mode = ttk.Frame(parent_frame, style='Blue.TFrame')
    frame_bouton_mode.grid(row=3, column=0, columnspan=2, sticky='ew', padx=5, pady=10)
    mode_selection = ttk.Combobox(frame_bouton_mode, values=["Chiffrer", "Déchiffrer"], textvariable=mode_var, width=15)
    mode_selection.current(0)
    mode_selection.pack(side=tk.LEFT, padx=5, expand=True)
    bouton_valider = ttk.Button(frame_bouton_mode, text="Exécuter Vernam", command=executer_vernam)
    bouton_valider.pack(side=tk.LEFT, padx=5, expand=True)
    
    sortie_message = _creer_zone_texte(parent_frame, "Résultat et Détails :", grid_row=4, is_output=True, height=8)
    
    ttk.Separator(parent_frame, orient=tk.HORIZONTAL).grid(row=6, column=0, columnspan=2, sticky='ew', pady=10)
    
    global affichage_tableau_vernam
    affichage_tableau_vernam = ttk.Frame(parent_frame, style='Blue.TFrame')

def afficher_widgets_hill(parent_frame):
    global entree_message, sortie_message, mode_var, cle_hill_var
    for widget in parent_frame.winfo_children(): widget.destroy()
    parent_frame.grid_columnconfigure(0, weight=1)
    parent_frame.grid_columnconfigure(1, weight=1)
    
    mode_var = tk.StringVar() 
    cle_hill_var = tk.StringVar()
    
    entree_message = _creer_zone_texte(parent_frame, "Message / Texte Chiffré :", grid_row=0, height=5)
    
    ttk.Label(parent_frame, text="Clé de Hill (Doit être une suite de lettres pour une matrice carrée) :", style='Blue.TLabel').grid(row=2, column=0, sticky='e', pady=5, padx=5)
    entree_cle = ttk.Entry(parent_frame, textvariable=cle_hill_var, width=20)
    entree_cle.grid(row=2, column=1, sticky='w', pady=5, padx=5)
    
    ttk.Label(parent_frame, text="NOTE : La clé doit avoir une longueur carrée ou une longueur de padding ('X') pour former une matrice clé inversible mod 26.", style='Blue.TLabel', font=('Arial', 7, 'italic')).grid(row=3, column=0, columnspan=2, sticky='ew', padx=5)
    
    frame_bouton_mode = ttk.Frame(parent_frame, style='Blue.TFrame')
    frame_bouton_mode.grid(row=4, column=0, columnspan=2, sticky='ew', padx=5, pady=10)
    mode_selection = ttk.Combobox(frame_bouton_mode, values=["Chiffrer", "Déchiffrer"], textvariable=mode_var, width=15)
    mode_selection.current(0)
    mode_selection.pack(side=tk.LEFT, padx=5, expand=True)
    bouton_valider = ttk.Button(frame_bouton_mode, text="Exécuter Hill", command=executer_hill)
    bouton_valider.pack(side=tk.LEFT, padx=5, expand=True)
    
    sortie_message = _creer_zone_texte(parent_frame, "Résultat et Détails :", grid_row=5, is_output=True, height=8)
    
    ttk.Separator(parent_frame, orient=tk.HORIZONTAL).grid(row=7, column=0, columnspan=2, sticky='ew', pady=10)
    
    global affichage_matrice_hill
    affichage_matrice_hill = ttk.Frame(parent_frame, style='Blue.TFrame')
    
# NOUVEAU: Widgets pour Delastelle
def afficher_widgets_delastelle(parent_frame):
    global entree_message, sortie_message, mode_var, periode_delastelle_var, cle_polybe_delastelle_var, type_polybe_delastelle_var
    global label_cle_polybe_delastelle_widget, entree_cle_polybe_delastelle_widget
    
    for widget in parent_frame.winfo_children(): widget.destroy()
    parent_frame.grid_columnconfigure(0, weight=1)
    parent_frame.grid_columnconfigure(1, weight=1)
    
    mode_var = tk.StringVar() 
    periode_delastelle_var = tk.StringVar(value="5") # Période par défaut
    cle_polybe_delastelle_var = tk.StringVar()
    type_polybe_delastelle_var = tk.StringVar(value="Standard")
    
    # 1. Zone Message
    entree_message = _creer_zone_texte(parent_frame, "Message / Texte Chiffré :", grid_row=0, height=5)
    
    # 2. Période 
    frame_periode = ttk.Frame(parent_frame, style='Blue.TFrame')
    frame_periode.grid(row=2, column=0, sticky='e', pady=5, padx=5)
    ttk.Label(frame_periode, text="Période (n) :", style='Blue.TLabel').pack(side=tk.LEFT)
    ttk.Entry(frame_periode, textvariable=periode_delastelle_var, width=5).pack(side=tk.LEFT, padx=5)
    
    # 3. Type de Grille Polybe pour la substitution
    frame_cle_polybe = ttk.Frame(parent_frame, style='Blue.TFrame')
    frame_cle_polybe.grid(row=2, column=1, sticky='w', pady=5, padx=5)
    
    ttk.Label(frame_cle_polybe, text="Grille Polybe :", style='Blue.TLabel').pack(side=tk.LEFT, padx=5)
    type_cle_selection = ttk.Combobox(frame_cle_polybe, values=["Standard", "Personnalisée"], textvariable=type_polybe_delastelle_var, width=15, state="readonly")
    type_cle_selection.pack(side=tk.LEFT, padx=5)
    
    # Widgets optionnels pour la clé de Polybe
    label_cle_polybe_delastelle_widget = ttk.Label(frame_cle_polybe, text="Mot-Clé :", style='Blue.TLabel')
    entree_cle_polybe_delastelle_widget = ttk.Entry(frame_cle_polybe, textvariable=cle_polybe_delastelle_var, width=10)
    
    type_polybe_delastelle_var.trace_add("write", toggle_cle_polybe_delastelle)
    
    # 4. Boutons et Mode (row 4)
    frame_bouton_mode = ttk.Frame(parent_frame, style='Blue.TFrame')
    frame_bouton_mode.grid(row=4, column=0, columnspan=2, sticky='ew', padx=5, pady=10)
    mode_selection = ttk.Combobox(frame_bouton_mode, values=["Chiffrer", "Déchiffrer"], textvariable=mode_var, width=15)
    mode_selection.current(0)
    mode_selection.pack(side=tk.LEFT, padx=5, expand=True)
    bouton_valider = ttk.Button(frame_bouton_mode, text="Exécuter Delastelle", command=executer_delastelle)
    bouton_valider.pack(side=tk.LEFT, padx=5, expand=True)
    
    # 5. Zone Résultat (row 5 & 6)
    sortie_message = _creer_zone_texte(parent_frame, "Résultat et Détails (Voir Tableau ci-dessous pour les étapes) :", grid_row=5, is_output=True, height=2) # Hauteur réduite pour laisser de la place au tableau
    
    # 6. Séparateur (row 7)
    ttk.Separator(parent_frame, orient=tk.HORIZONTAL).grid(row=6, column=0, columnspan=2, sticky='ew', pady=10)
    
    # 7. AFFICHAGE DU TABLEAU D'AIDE
    global affichage_tableau_delastelle
    affichage_tableau_delastelle = ttk.Frame(parent_frame, style='Blue.TFrame')
    
    
# --- LOGIQUE DE SÉLECTION D'ALGORITHME ---

def afficher_widgets_moderne(parent_frame):
    for widget in parent_frame.winfo_children(): widget.destroy()
    ttk.Label(parent_frame, text="Contenu pour les algorithmes AES, RSA, etc. (À DÉVELOPPER)", style='Blue.TLabel').pack(pady=50, padx=20)

def afficher_widgets_message_initial(parent_frame):
    for widget in parent_frame.winfo_children(): widget.destroy()
    parent_frame.grid_columnconfigure(0, weight=1)
    parent_frame.grid_rowconfigure(0, weight=1)
    ttk.Label(parent_frame, text="Veuillez choisir un algorithme de chiffrement ci-dessus ⬆️", 
              style='Blue.TLabel', font=('Arial', 12, 'bold')).grid(row=0, column=0, padx=20, pady=50, sticky='nsew')

def on_algo_select(event):
    
    masquer_roue_cesar() 
    masquer_grille_polybe() 
    masquer_tableau_atbash()
    masquer_tableau_atbah() 
    masquer_tableau_albam() 
    masquer_matrice_vigenere() 
    masquer_tableau_vernam() 
    masquer_matrice_hill() 
    masquer_tableau_delastelle() 

    selection = algo_var.get()
    parent_frame = frame_algorithme_contenu
    
    if selection == "Chiffrement de César":
        afficher_widgets_cesar(parent_frame)
    elif selection == "Chiffrement du Carré de Polybe":
        afficher_widgets_polybe(parent_frame)
    elif selection == "Chiffrement de Atbash": 
        afficher_widgets_atbash(parent_frame)
    elif selection == "Chiffrement de Atbah": 
        afficher_widgets_atbah_methode(parent_frame)
    elif selection == "Chiffrement de Albam": 
        afficher_widgets_albam(parent_frame)
    elif selection == "Chiffrement de Vigenère": 
        afficher_widgets_vigenere(parent_frame)
    elif selection == "Chiffrement de Vernam": 
        afficher_widgets_vernam(parent_frame)
    elif selection == "Chiffrement de Hill": 
        afficher_widgets_hill(parent_frame)
    elif selection == "Chiffrement de Delastelle (Bifide)":
        afficher_widgets_delastelle(parent_frame)
    elif selection == "Sélectionnez un algorithme":
        afficher_widgets_message_initial(parent_frame)


# --- CRÉATION DE L'INTERFACE PRINCIPALE ---
fenetre = tk.Tk()
fenetre.title("Application de Chiffrement (Classique & Moderne)")

style = ttk.Style()
style.configure('Blue.TFrame', background='#CCEEFF') 
style.configure('Blue.TLabel', background='#CCEEFF') 

notebook = ttk.Notebook(fenetre)
notebook.pack(pady=10, padx=10, fill='both', expand=True)

frame_classique = ttk.Frame(notebook, padding="10", style='Blue.TFrame')
notebook.add(frame_classique, text='Classique')
frame_classique.grid_columnconfigure(0, weight=1)
frame_classique.grid_rowconfigure(1, weight=1)

frame_selecteur = ttk.Frame(frame_classique, style='Blue.TFrame')
frame_selecteur.grid(row=0, column=0, pady=10, padx=10, sticky='ew')
ttk.Label(frame_selecteur, text="Algorithme :", style='Blue.TLabel').pack(side=tk.LEFT, padx=5)

algo_var = tk.StringVar(value="Sélectionnez un algorithme") 
algo_selection = ttk.Combobox(frame_selecteur, 
                             values=["Chiffrement de César", 
                                     "Chiffrement du Carré de Polybe", 
                                     "Chiffrement de Atbash", 
                                     "Chiffrement de Atbah", 
                                     "Chiffrement de Albam", 
                                     "Chiffrement de Vigenère",
                                     "Chiffrement de Vernam", 
                                     "Chiffrement de Hill", 
                                     "Chiffrement de Delastelle (Bifide)"
                                     ], 
                             textvariable=algo_var, 
                             width=30,
                             state="readonly") 
algo_selection.pack(side=tk.LEFT, padx=10)
algo_selection.bind("<<ComboboxSelected>>", on_algo_select)

frame_algorithme_contenu = ttk.Frame(frame_classique, style='Blue.TFrame')
frame_algorithme_contenu.grid(row=1, column=0, padx=10, pady=10, sticky='nsew')

frame_moderne = ttk.Frame(notebook, padding="10", style='Blue.TFrame')
notebook.add(frame_moderne, text='Moderne')
afficher_widgets_moderne(frame_moderne)


# --- INITIALISATION AU LANCEMENT ---
afficher_widgets_message_initial(frame_algorithme_contenu)
# ----------------------------------

fenetre.after(10, lambda: center_window(fenetre))
fenetre.mainloop()
