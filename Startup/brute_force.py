import hmac
import hashlib

# Données fournies
targets = [
    {"msg": "Amazing certificate service", "sig": "2cc7e1f1be4ec28f766e46a2d76a5590d5a2476c20c0ed01adc4cd734b2c5620"},
    {"msg": "Best PKI platform ever", "sig": "e71764222ca4d6b3430d7f067f6cafe1d744ab1d780dfb5edaa5256ce170c0f8"},
    {"msg": "Secure and reliable CA", "sig": "cc924114c1799682b51ef77762926a4e788f11ec18f55b1ee8f3368a0de71c8d"}
]

def crack_hmac(wordlist_path):
    print(f"[*] Tentative de brute force sur {len(targets)} signatures...")
    
    try:
        with open(wordlist_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                key = line.strip()
                # On teste la clé sur le premier message
                key_bytes = key.encode('utf-8')
                msg_bytes = targets[0]["msg"].encode('utf-8')
                
                guess = hmac.new(key_bytes, msg_bytes, hashlib.sha256).hexdigest()
                
                if guess == targets[0]["sig"]:
                    print(f"\n[!] CLÉ TROUVÉE : {key}")
                    return key
    except FileNotFoundError:
        print("Erreur : Fichier dictionnaire introuvable.")
    
    print("\n[-] Clé non trouvée dans ce dictionnaire.")
    return None

# Utilisation avec un fichier de mots de passe (ex: rockyou.txt)
crack_hmac("/usr/share/wordlists/seclists/Passwords/scraped-JWT-secrets.txt")
