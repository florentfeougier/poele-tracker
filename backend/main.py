import os, sqlite3, json
from datetime import datetime, timedelta
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
from jose import JWTError, jwt

SECRET_KEY = os.getenv("JWT_SECRET", "secret")
ADMIN_PWD = os.getenv("ADMIN_PASSWORD", "admin")
DB_PATH = "/app/data/poele.db"

# CORRECTION CRUCIALE : On tronque à 72 caractères max pour éviter le crash bcrypt
SAFE_ADMIN_PWD = ADMIN_PWD[:72]

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()
app = FastAPI(title="Poêle Tracker API")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    db = get_db()
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT);
        CREATE TABLE IF NOT EXISTS brands (id INTEGER PRIMARY KEY, name TEXT UNIQUE, prix_sac REAL, kg_par_sac REAL DEFAULT 15, essence TEXT, humidite REAL, origine TEXT, notes TEXT);
        CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, t TEXT, type TEXT, puissance TEXT, consigne REAL, note TEXT);
        CREATE TABLE IF NOT EXISTS stock_events (id INTEGER PRIMARY KEY, t TEXT, action TEXT, brand_id INTEGER, nb_sacs INTEGER, kg REAL, niveau_avant TEXT, niveau_apres TEXT, prix_sac REAL, magasin TEXT, note TEXT);
        CREATE TABLE IF NOT EXISTS readings (id INTEGER PRIMARY KEY, t TEXT, lieu TEXT, temp REAL, hum REAL, vent INTEGER DEFAULT 0, pluie INTEGER DEFAULT 0, neige INTEGER DEFAULT 0, note TEXT);
        CREATE TABLE IF NOT EXISTS edf_data (date TEXT PRIMARY KEY, watts TEXT);
    """)
    cursor = db.execute("SELECT id FROM users WHERE username='admin'")
    if not cursor.fetchone():
        db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", ("admin", pwd_context.hash(SAFE_ADMIN_PWD)))
    
    marques = [
        ("Alpin Pellet Bio", 5.99, 15, "pin, sapin, épicéa", 10.0, "France", ""),
        ("Cogra", 5.90, 15, "pin, sapin, épicéa (100% résineux)", 10.0, "France (Aveyron, Haute-Loire)", "")
    ]
    for m in marques:
        db.execute("INSERT OR IGNORE INTO brands (name, prix_sac, kg_par_sac, essence, humidite, origine, notes) VALUES (?, ?, ?, ?, ?, ?, ?)", m)
    db.commit()
    db.close()

init_db()

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=["HS256"])
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Token invalide")

@app.post("/api/login")
def login(username: str, password: str):
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    db.close()
    if user and pwd_context.verify(password[:72], user["password_hash"]):
        token = jwt.encode({"sub": user["username"], "exp": datetime.utcnow() + timedelta(days=30)}, SECRET_KEY)
        return {"access_token": token, "token_type": "bearer"}
    raise HTTPException(status_code=401, detail="Identifiants incorrects")

@app.post("/api/events", dependencies=[Depends(verify_token)])
def add_event(type: str, t: str = None, puissance: str = "P1", consigne: float = 21.0, note: str = None):
    db = get_db()
    timestamp = t or datetime.now().isoformat()
    db.execute("INSERT INTO events (t, type, puissance, consigne, note) VALUES (?, ?, ?, ?, ?)", (timestamp, type, puissance, consigne, note))
    db.commit()
    db.close()
    return {"status": "ok"}

@app.post("/api/stock", dependencies=[Depends(verify_token)])
def add_stock(action: str, t: str = None, brand_id: int = None, nb_sacs: int = 0, kg: float = 0.0, niveau_avant: str = None, niveau_apres: str = None, prix_sac: float = 0.0, magasin: str = None, note: str = None):
    db = get_db()
    timestamp = t or datetime.now().isoformat()
    db.execute("INSERT INTO stock_events (t, action, brand_id, nb_sacs, kg, niveau_avant, niveau_apres, prix_sac, magasin, note) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", 
               (timestamp, action, brand_id, nb_sacs, kg, niveau_avant, niveau_apres, prix_sac, magasin, note))
    db.commit()
    db.close()
    return {"status": "ok"}

@app.post("/api/readings", dependencies=[Depends(verify_token)])
def add_reading(lieu: str, temp: float, t: str = None, hum: float = None, vent: int = 0, pluie: int = 0, neige: int = 0, note: str = None):
    db = get_db()
    timestamp = t or datetime.now().isoformat()
    db.execute("INSERT INTO readings (t, lieu, temp, hum, vent, pluie, neige, note) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", 
               (timestamp, lieu, temp, hum, vent, pluie, neige, note))
    db.commit()
    db.close()
    return {"status": "ok"}

@app.get("/api/brands", dependencies=[Depends(verify_token)])
def list_brands():
    db = get_db()
    brands = [dict(row) for row in db.execute("SELECT * FROM brands ORDER BY name").fetchall()]
    db.close()
    return brands

@app.post("/api/edf/import", dependencies=[Depends(verify_token)])
async def import_edf(file: UploadFile = File(...)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(400, "Format CSV requis")
    content = await file.read()
    lines = content.decode('utf-8').strip().split('\n')
    db = get_db()
    jours_importes, erreurs = [], []
    current_date, current_values = None, []
    
    for line in lines[2:]:
        parts = line.strip().split(';')
        if len(parts) == 3 and parts[1] == '' and parts[2] == '':
            if current_date and len(current_values) == 48:
                reordered = [current_values[0]] + list(reversed(current_values[1:]))
                db.execute("INSERT OR REPLACE INTO edf_data (date, watts) VALUES (?, ?)", (current_date, json.dumps(reordered)))
                jours_importes.append(current_date)
            try:
                current_date = datetime.strptime(parts[0], '%d/%m/%Y').strftime('%Y-%m-%d')
                current_values = []
            except ValueError:
                current_date = None
        elif len(parts) == 3 and current_date:
            try:
                current_values.append(int(parts[1]))
            except ValueError:
                pass
    
    if current_date and len(current_values) == 48:
        reordered = [current_values[0]] + list(reversed(current_values[1:]))
        db.execute("INSERT OR REPLACE INTO edf_data (date, watts) VALUES (?, ?)", (current_date, json.dumps(reordered)))
        jours_importes.append(current_date)
        
    db.commit()
    db.close()
    return {"jours_importes": len(jours_importes), "dates": sorted(jours_importes), "erreurs": erreurs}

@app.get("/api/dashboard", dependencies=[Depends(verify_token)])
def get_dashboard():
    db = get_db()
    events = [dict(row) for row in db.execute("SELECT * FROM events ORDER BY t DESC LIMIT 10").fetchall()]
    readings = [dict(row) for row in db.execute("SELECT * FROM readings ORDER BY t DESC LIMIT 5").fetchall()]
    stock = [dict(row) for row in db.execute("SELECT * FROM stock_events ORDER BY t DESC LIMIT 5").fetchall()]
    db.close()
    return {"events": events, "readings": readings, "stock": stock}


# --- STATISTIQUES ---
@app.get("/api/stats/today", dependencies=[Depends(verify_token)])
def stats_today():
    db = get_db()
    today = datetime.now().date().isoformat()
    
    # 1. Durée de marche aujourd'hui
    events = db.execute("SELECT * FROM events WHERE date(t) = ? ORDER BY t", (today,)).fetchall()
    duree_totale = 0
    dernier_allumage = None
    for e in events:
        if e["type"] == "allumage":
            dernier_allumage = datetime.fromisoformat(e["t"])
        elif e["type"] == "arret" and dernier_allumage:
            arret = datetime.fromisoformat(e["t"])
            duree_totale += (arret - dernier_allumage).total_seconds() / 3600
            dernier_allumage = None
    if dernier_allumage:
        duree_totale += (datetime.now() - dernier_allumage).total_seconds() / 3600
    
    # 2. Calcul du stock FIABLE (avec inventaire)
    dernier_inv = db.execute("SELECT nb_sacs, t FROM stock_events WHERE action='inventaire' ORDER BY t DESC LIMIT 1").fetchone()
    
    if dernier_inv:
        # On prend le dernier inventaire comme base, et on ajoute/soustrait ce qui s'est passé DEPUIS
        date_inv = dernier_inv["t"].split("T")[0]
        base_sacs = dernier_inv["nb_sacs"]
        achats_dep = db.execute("SELECT COALESCE(SUM(nb_sacs),0) FROM stock_events WHERE action='achat' AND date(t) > ?", (date_inv,)).fetchone()[0]
        verses_dep = db.execute("SELECT COALESCE(SUM(nb_sacs),0) FROM stock_events WHERE action='versement' AND date(t) > ?", (date_inv,)).fetchone()[0]
        stock_sacs = base_sacs + achats_dep - verses_dep
    else:
        # Fallback : si aucun inventaire n'a jamais été fait, on fait la somme totale (moins fiable)
        achats = db.execute("SELECT COALESCE(SUM(nb_sacs),0) FROM stock_events WHERE action='achat'").fetchone()[0]
        verses = db.execute("SELECT COALESCE(SUM(nb_sacs),0) FROM stock_events WHERE action='versement'").fetchone()[0]
        stock_sacs = achats - verses
    
    # 3. Conso moyenne kg/jour (basée sur les 2 derniers versements)
    fills = db.execute("SELECT t, nb_sacs FROM stock_events WHERE action='versement' ORDER BY t DESC LIMIT 2").fetchall()
    kg_jour = None
    if len(fills) >= 2:
        t1 = datetime.fromisoformat(fills[1]["t"])
        t2 = datetime.fromisoformat(fills[0]["t"])
        jours = (t2 - t1).total_seconds() / 86400
        if jours > 0:
            kg = fills[1]["nb_sacs"] * 15
            kg_jour = kg / jours
    
    # 4. Montée T° aujourd'hui (cuisine)
    readings = db.execute("SELECT temp FROM readings WHERE date(t) = ? AND lieu='cuisine' ORDER BY t", (today,)).fetchall()
    temps = [r["temp"] for r in readings if r["temp"]]
    temp_min = min(temps) if temps else None
    temp_max = max(temps) if temps else None
    montee_temp = round(temp_max - temp_min, 1) if temp_min and temp_max else None
    
    # 5. Coût et autonomie
    prix_sac = db.execute("SELECT prix_sac FROM brands LIMIT 1").fetchone()
    prix = prix_sac["prix_sac"] if prix_sac else 6.0
    cout_jour = round((kg_jour or 0) * prix / 15, 2) if kg_jour else 0
    jours_autonomie = round(stock_sacs * 15 / kg_jour, 1) if kg_jour and kg_jour > 0 else None
    
    db.close()
    return {
        "duree_marche_h": round(duree_totale, 2),
        "stock_sacs": stock_sacs,
        "kg_jour": round(kg_jour, 2) if kg_jour else None,
        "montee_temp": montee_temp,
        "cout_jour": cout_jour,
        "jours_autonomie": jours_autonomie
    }

# AJOUT : Endpoint pour enregistrer un inventaire
@app.post("/api/inventory", dependencies=[Depends(verify_token)])
def add_inventory(nb_sacs: int, t: str = None):
    db = get_db()
    timestamp = t or datetime.now().isoformat()
    db.execute("INSERT INTO stock_events (t, action, nb_sacs, kg) VALUES (?, 'inventaire', ?, ?)", 
               (timestamp, nb_sacs, nb_sacs * 15))
    db.commit()
    db.close()
    return {"status": "ok", "message": f"Inventaire de {nb_sacs} sacs enregistré."}

@app.get("/api/stats/history", dependencies=[Depends(verify_token)])
def stats_history(days: int = 7):
    db = get_db()
    history = []
    for i in range(days):
        date = (datetime.now() - timedelta(days=i)).date().isoformat()
        
        # Durée marche
        events = db.execute("SELECT * FROM events WHERE date(t) = ? ORDER BY t", (date,)).fetchall()
        duree = 0
        dernier = None
        for e in events:
            if e["type"] == "allumage":
                dernier = datetime.fromisoformat(e["t"])
            elif e["type"] == "arret" and dernier:
                duree += (datetime.fromisoformat(e["t"]) - dernier).total_seconds() / 3600
                dernier = None
        
        # T° extérieure
        ext = db.execute("SELECT temp FROM readings WHERE date(t) = ? AND lieu='exterieur' LIMIT 1", (date,)).fetchone()
        
        # Conso EDF (kWh = somme des W * 0.5h / 1000)
        edf = db.execute("SELECT watts FROM edf_data WHERE date = ?", (date,)).fetchone()
        kwh = 0
        if edf:
            watts = json.loads(edf["watts"])
            kwh = sum(watts) * 0.5 / 1000
        
        history.append({
            "date": date,
            "duree_h": round(duree, 2),
            "temp_ext": ext["temp"] if ext else None,
            "kwh": round(kwh, 2)
        })
    
    db.close()
    return list(reversed(history))

@app.get("/api/edf/day", dependencies=[Depends(verify_token)])
def edf_day(date: str):
    db = get_db()
    edf = db.execute("SELECT watts FROM edf_data WHERE date = ?", (date,)).fetchone()
    events = db.execute("SELECT * FROM events WHERE date(t) = ? ORDER BY t", (date,)).fetchall()
    db.close()
    return {
        "date": date,
        "watts": json.loads(edf["watts"]) if edf else [],
        "events": [dict(e) for e in events]
    }

# --- DASHBOARD COMPLET STYLE WEATHER APP ---
@app.get("/api/stats/dashboard", dependencies=[Depends(verify_token)])
def stats_dashboard():
    db = get_db()
    today = datetime.now().date().isoformat()
    now = datetime.now()
    
    # 1. Dernière T° cuisine et extérieure
    last_cuisine = db.execute("SELECT temp FROM readings WHERE lieu='cuisine' ORDER BY t DESC LIMIT 1").fetchone()
    last_ext = db.execute("SELECT temp FROM readings WHERE lieu='exterieur' ORDER BY t DESC LIMIT 1").fetchone()
    
    # 2. Min/Max cuisine aujourd'hui
    readings_c = db.execute("SELECT temp FROM readings WHERE date(t) = ? AND lieu='cuisine'", (today,)).fetchall()
    temps_c = [r["temp"] for r in readings_c if r["temp"]]
    t_min = round(min(temps_c), 1) if temps_c else None
    t_max = round(max(temps_c), 1) if temps_c else None
    
    # 3. Humidité dernière
    last_hum = db.execute("SELECT hum FROM readings WHERE hum IS NOT NULL ORDER BY t DESC LIMIT 1").fetchone()
    
    # 4. Durée de marche aujourd'hui
    events = db.execute("SELECT * FROM events WHERE date(t) = ? ORDER BY t", (today,)).fetchall()
    duree = 0
    dernier = None
    for e in events:
        if e["type"] == "allumage":
            dernier = datetime.fromisoformat(e["t"])
        elif e["type"] == "arret" and dernier:
            duree += (datetime.fromisoformat(e["t"]) - dernier).total_seconds() / 3600
            dernier = None
    if dernier:
        duree += (now - dernier).total_seconds() / 3600
    
    # 5. Stock (avec inventaire)
    dernier_inv = db.execute("SELECT nb_sacs, t FROM stock_events WHERE action='inventaire' ORDER BY t DESC LIMIT 1").fetchone()
    if dernier_inv:
        date_inv = dernier_inv["t"].split("T")[0]
        base = dernier_inv["nb_sacs"]
        achats_dep = db.execute("SELECT COALESCE(SUM(nb_sacs),0) FROM stock_events WHERE action='achat' AND date(t) > ?", (date_inv,)).fetchone()[0]
        verses_dep = db.execute("SELECT COALESCE(SUM(nb_sacs),0) FROM stock_events WHERE action='versement' AND date(t) > ?", (date_inv,)).fetchone()[0]
        stock = base + achats_dep - verses_dep
    else:
        achats = db.execute("SELECT COALESCE(SUM(nb_sacs),0) FROM stock_events WHERE action='achat'").fetchone()[0]
        verses = db.execute("SELECT COALESCE(SUM(nb_sacs),0) FROM stock_events WHERE action='versement'").fetchone()[0]
        stock = achats - verses
    
    # 6. Conso kg/j
    fills = db.execute("SELECT t, nb_sacs FROM stock_events WHERE action='versement' ORDER BY t DESC LIMIT 2").fetchall()
    kg_jour = None
    if len(fills) >= 2:
        t1 = datetime.fromisoformat(fills[1]["t"])
        t2 = datetime.fromisoformat(fills[0]["t"])
        jours = (t2 - t1).total_seconds() / 86400
        if jours > 0:
            kg_jour = round((fills[1]["nb_sacs"] * 15) / jours, 2)
    
    # 7. Coût
    prix_sac = db.execute("SELECT prix_sac FROM brands LIMIT 1").fetchone()
    prix = prix_sac["prix_sac"] if prix_sac else 6.0
    cout = round((kg_jour or 0) * prix / 15, 2) if kg_jour else 0
    
    # 8. kWh EDF aujourd'hui
    edf = db.execute("SELECT watts FROM edf_data WHERE date = ?", (today,)).fetchone()
    kwh = 0
    if edf:
        watts = json.loads(edf["watts"])
        kwh = round(sum(watts) * 0.5 / 1000, 2)
    
    # 9. Lever/coucher soleil (approximation pour Puy-Saint-André en décembre)
    # On utilise une formule simple ou on pourrait appeler Open-Meteo
    # Pour décembre à 1300m d'alt : ~8h05 lever, ~17h00 coucher
    sunrise = "08:05"
    sunset = "17:00"
    
    db.close()
    return {
        "temp_cuisine": last_cuisine["temp"] if last_cuisine else None,
        "temp_ext": last_ext["temp"] if last_ext else None,
        "temp_min": t_min,
        "temp_max": t_max,
        "humidite": last_hum["hum"] if last_hum else None,
        "duree_marche_h": round(duree, 2),
        "stock_sacs": stock,
        "kg_jour": kg_jour,
        "cout_jour": cout,
        "kwh": kwh,
        "sunrise": sunrise,
        "sunset": sunset,
        "date": now.strftime("%A, %H:%M")
    }

@app.get("/api/readings/today", dependencies=[Depends(verify_token)])
def readings_today(lieu: str = None):
    db = get_db()
    today = datetime.now().date().isoformat()
    query = "SELECT * FROM readings WHERE date(t) = ?"
    params = [today]
    if lieu:
        query += " AND lieu = ?"
        params.append(lieu)
    query += " ORDER BY t"
    rows = [dict(r) for r in db.execute(query, params).fetchall()]
    db.close()
    return rows
