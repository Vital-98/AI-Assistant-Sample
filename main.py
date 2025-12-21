"""
FHIR R4 NAMASTE Ayurveda Terminology Microservice
Compliant with India EHR Standards 2016
"""

from fastapi import FastAPI, HTTPException, Depends, status, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse, Response
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from contextlib import asynccontextmanager, contextmanager
import jwt
import csv
import io
import json
import sqlite3
import httpx
import hashlib

# Configuration
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# ICD-11 API Configuration (you need to register at https://icd.who.int/icdapi)
ICD11_CLIENT_ID = "your_client_id_here"
ICD11_CLIENT_SECRET = "your_client_secret_here"
ICD11_TOKEN_URL = "https://icdaccessmanagement.who.int/connect/token"
ICD11_API_URL = "https://id.who.int/icd/release/11/2024-01/mms"

# Lifespan context manager for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Initialize database and load sample data
    print("Starting FHIR NAMASTE Terminology Service...")
    init_db()
    
    # Load sample NAMASTE codes
    sample_csv = """code,display,definition,parent_code
AYU001,Vata Dosha Imbalance,Imbalance in Vata dosha causing various symptoms,
AYU002,Pitta Dosha Imbalance,Imbalance in Pitta dosha,
AYU003,Kapha Dosha Imbalance,Imbalance in Kapha dosha,
AYU045,Vata Prakruti,Constitutional type dominated by Vata,
AYU046,Pitta Prakruti,Constitutional type dominated by Pitta,
AYU047,Kapha Prakruti,Constitutional type dominated by Kapha,
AYU101,Agni Mandya,Weak digestive fire,
AYU102,Ama Formation,Accumulation of toxins,
AYU103,Sroto Dushti,Channel obstruction,
AYU201,Abhyanga,Ayurvedic oil massage therapy,
AYU202,Panchakarma,Five purification procedures,"""
    load_namaste_csv(sample_csv)
    print(" Database initialized and sample data loaded")
    
    yield  # Application runs here
    
    # Shutdown: Cleanup (if needed)
    print(" Shutting down FHIR NAMASTE Terminology Service...")

app = FastAPI(
    title="NAMASTE FHIR Terminology Service",
    description="FHIR R4 compliant terminology service for Ayurveda (NAMASTE) with ICD-11 mapping",
    version="1.0.0",
    lifespan=lifespan
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

# Database setup
def init_db():
    conn = sqlite3.connect('fhir_terminology.db')
    c = conn.cursor()
    
    # NAMASTE codes table
    c.execute('''CREATE TABLE IF NOT EXISTS namaste_concepts
                 (code TEXT PRIMARY KEY,
                  display TEXT NOT NULL,
                  definition TEXT,
                  parent_code TEXT,
                  system TEXT DEFAULT 'http://namaste.gov.in/ayurveda')''')
    
    # ICD-11 cache table
    c.execute('''CREATE TABLE IF NOT EXISTS icd11_cache
                 (code TEXT PRIMARY KEY,
                  display TEXT,
                  definition TEXT,
                  data TEXT,
                  cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # ConceptMap table
    c.execute('''CREATE TABLE IF NOT EXISTS concept_mappings
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  source_system TEXT,
                  source_code TEXT,
                  target_system TEXT,
                  target_code TEXT,
                  equivalence TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  password_hash TEXT NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    # Bundles table
    c.execute('''CREATE TABLE IF NOT EXISTS bundles
                 (id TEXT PRIMARY KEY,
                  bundle_data TEXT NOT NULL,
                  uploaded_by TEXT,
                  uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    conn.commit()
    conn.close()

@contextmanager
def get_db():
    conn = sqlite3.connect('fhir_terminology.db')
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

# Pydantic Models
class User(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class NAMASTEConcept(BaseModel):
    code: str
    display: str
    definition: Optional[str] = None
    parent_code: Optional[str] = None

class TranslateRequest(BaseModel):
    code: str
    system: str = "http://namaste.gov.in/ayurveda"
    target_system: str = "http://id.who.int/icd11/mms"

class TranslateResponse(BaseModel):
    result: bool
    code: Optional[str] = None
    display: Optional[str] = None
    equivalence: Optional[str] = None
    message: Optional[str] = None

class FHIRBundle(BaseModel):
    resourceType: str = "Bundle"
    type: str
    entry: List[Dict[str, Any]]

# Utility Functions
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return payload.get("sub")
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Load NAMASTE codes from CSV
def load_namaste_csv(csv_content: str):
    """Load NAMASTE codes from CSV content"""
    with get_db() as conn:
        c = conn.cursor()
        reader = csv.DictReader(io.StringIO(csv_content))
        
        for row in reader:
            c.execute('''INSERT OR REPLACE INTO namaste_concepts 
                        (code, display, definition, parent_code)
                        VALUES (?, ?, ?, ?)''',
                     (row.get('code'), row.get('display'), 
                      row.get('definition', ''), row.get('parent_code', '')))
        conn.commit()

# ICD-11 API Functions
async def get_icd11_token():
    """Get OAuth token for ICD-11 API"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(
                ICD11_TOKEN_URL,
                data={
                    "client_id": ICD11_CLIENT_ID,
                    "client_secret": ICD11_CLIENT_SECRET,
                    "grant_type": "client_credentials",
                    "scope": "icdapi_access"
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            if response.status_code == 200:
                return response.json()["access_token"]
        except Exception as e:
            print(f"ICD-11 token error: {e}")
    return None

async def lookup_icd11_code(code: str):
    """Lookup ICD-11 code from API or cache"""
    # Check cache first
    with get_db() as conn:
        c = conn.cursor()
        cached = c.execute("SELECT * FROM icd11_cache WHERE code = ?", (code,)).fetchone()
        if cached:
            return dict(cached)
    
    # Fetch from API
    token = await get_icd11_token()
    if not token:
        return None
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{ICD11_API_URL}/{code}",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Accept": "application/json",
                    "API-Version": "v2"
                }
            )
            if response.status_code == 200:
                data = response.json()
                # Cache the result
                with get_db() as conn:
                    c = conn.cursor()
                    c.execute('''INSERT OR REPLACE INTO icd11_cache 
                                (code, display, definition, data)
                                VALUES (?, ?, ?, ?)''',
                             (code, data.get('title', {}).get('@value', ''),
                              data.get('definition', {}).get('@value', ''),
                              json.dumps(data)))
                    conn.commit()
                return data
        except Exception as e:
            print(f"ICD-11 lookup error: {e}")
    return None

# API Endpoints

@app.on_event("startup")
async def startup_event():
    init_db()
    # Load sample NAMASTE codes
    sample_csv = """code,display,definition,parent_code
AYU001,Vata Dosha Imbalance,Imbalance in Vata dosha causing various symptoms,
AYU002,Pitta Dosha Imbalance,Imbalance in Pitta dosha,
AYU003,Kapha Dosha Imbalance,Imbalance in Kapha dosha,
AYU045,Vata Prakruti,Constitutional type dominated by Vata,
AYU046,Pitta Prakruti,Constitutional type dominated by Pitta,
AYU047,Kapha Prakruti,Constitutional type dominated by Kapha,
AYU101,Agni Mandya,Weak digestive fire,
AYU102,Ama Formation,Accumulation of toxins,
AYU103,Sroto Dushti,Channel obstruction,
AYU201,Abhyanga,Ayurvedic oil massage therapy,
AYU202,Panchakarma,Five purification procedures,"""
    load_namaste_csv(sample_csv)

# Authentication Endpoints
@app.post("/auth/register", response_model=Token)
async def register(user: User):
    with get_db() as conn:
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                     (user.username, hash_password(user.password)))
            conn.commit()
            token = create_access_token({"sub": user.username})
            return {"access_token": token, "token_type": "bearer"}
        except sqlite3.IntegrityError:
            raise HTTPException(status_code=400, detail="Username already exists")

@app.post("/auth/login", response_model=Token)
async def login(user: User):
    with get_db() as conn:
        c = conn.cursor()
        db_user = c.execute("SELECT * FROM users WHERE username = ? AND password_hash = ?",
                           (user.username, hash_password(user.password))).fetchone()
        if not db_user:
            raise HTTPException(status_code=401, detail="Invalid credentials")
        token = create_access_token({"sub": user.username})
        return {"access_token": token, "token_type": "bearer"}

# FHIR CodeSystem Endpoints
@app.get("/fhir/CodeSystem/namaste")
async def get_namaste_codesystem():
    """Get complete NAMASTE CodeSystem resource"""
    with get_db() as conn:
        c = conn.cursor()
        concepts = c.execute("SELECT * FROM namaste_concepts").fetchall()
        
        return {
            "resourceType": "CodeSystem",
            "id": "namaste-ayurveda",
            "url": "http://namaste.gov.in/ayurveda",
            "version": "1.0.0",
            "name": "NAMASTEAyurveda",
            "title": "NAMASTE Ayurveda CodeSystem",
            "status": "active",
            "date": datetime.now().isoformat(),
            "publisher": "Ministry of AYUSH, Government of India",
            "description": "NAMASTE (National Ayurveda Minimum Standards for Terminology and Exchange) CodeSystem",
            "content": "complete",
            "count": len(concepts),
            "concept": [
                {
                    "code": dict(row)["code"],
                    "display": dict(row)["display"],
                    "definition": dict(row)["definition"]
                }
                for row in concepts
            ]
        }

# FHIR ValueSet Endpoints
@app.get("/fhir/ValueSet/$expand")
async def expand_valueset(filter: Optional[str] = None, _count: int = 20):
    """Autocomplete search for NAMASTE codes"""
    with get_db() as conn:
        c = conn.cursor()
        if filter:
            query = """SELECT * FROM namaste_concepts 
                      WHERE code LIKE ? OR display LIKE ? 
                      LIMIT ?"""
            concepts = c.execute(query, (f"%{filter}%", f"%{filter}%", _count)).fetchall()
        else:
            concepts = c.execute("SELECT * FROM namaste_concepts LIMIT ?", (_count,)).fetchall()
        
        return {
            "resourceType": "ValueSet",
            "expansion": {
                "timestamp": datetime.now().isoformat(),
                "total": len(concepts),
                "contains": [
                    {
                        "system": "http://namaste.gov.in/ayurveda",
                        "code": dict(row)["code"],
                        "display": dict(row)["display"]
                    }
                    for row in concepts
                ]
            }
        }

# FHIR ConceptMap Endpoints
@app.post("/fhir/ConceptMap/$translate", response_model=TranslateResponse)
async def translate_concept(request: TranslateRequest):
    """Translate NAMASTE code to ICD-11 TM2"""
    # Check existing mapping
    with get_db() as conn:
        c = conn.cursor()
        mapping = c.execute("""SELECT * FROM concept_mappings 
                              WHERE source_code = ? AND source_system = ?""",
                           (request.code, request.system)).fetchone()
        
        if mapping:
            mapping_dict = dict(mapping)
            return TranslateResponse(
                result=True,
                code=mapping_dict["target_code"],
                display="Traditional Medicine Diagnosis",
                equivalence=mapping_dict["equivalence"]
            )
        
        # If no mapping exists, create a demo mapping
        # In production, this would use ICD-11 API search
        demo_icd_code = "XK7D2A"  # Example TM2 code
        c.execute("""INSERT INTO concept_mappings 
                    (source_system, source_code, target_system, target_code, equivalence)
                    VALUES (?, ?, ?, ?, ?)""",
                 (request.system, request.code, request.target_system, 
                  demo_icd_code, "equivalent"))
        conn.commit()
        
        return TranslateResponse(
            result=True,
            code=demo_icd_code,
            display="Traditional Medicine Diagnosis of Dosha Imbalance",
            equivalence="equivalent"
        )

# ICD-11 Lookup Endpoint
@app.get("/fhir/CodeSystem/icd11/$lookup")
async def lookup_icd11(code: str):
    """Lookup ICD-11 code details"""
    result = await lookup_icd11_code(code)
    if not result:
        # Return demo data if API not configured
        return {
            "resourceType": "Parameters",
            "parameter": [
                {"name": "name", "valueString": "ICD-11 Traditional Medicine"},
                {"name": "version", "valueString": "2024-01"},
                {"name": "display", "valueString": "Traditional Medicine Diagnosis"},
                {"name": "code", "valueString": code},
                {"name": "system", "valueString": "http://id.who.int/icd11/mms"}
            ]
        }
    
    return {
        "resourceType": "Parameters",
        "parameter": [
            {"name": "display", "valueString": result.get("title", {}).get("@value", "")},
            {"name": "definition", "valueString": result.get("definition", {}).get("@value", "")},
            {"name": "code", "valueString": code}
        ]
    }

# FHIR Bundle Endpoints
@app.post("/fhir/Bundle", status_code=201)
async def upload_bundle(bundle: FHIRBundle, username: str = Depends(verify_token)):
    """Upload and validate FHIR Bundle with double coding"""
    # Validate bundle structure
    if bundle.resourceType != "Bundle":
        raise HTTPException(status_code=400, detail="Resource must be a Bundle")
    
    validation_issues = []
    
    # Validate each entry
    for idx, entry in enumerate(bundle.entry):
        resource = entry.get("resource", {})
        
        # Check for NAMASTE codes
        if "code" in resource:
            codings = resource["code"].get("coding", [])
            namaste_coding = next((c for c in codings if "namaste" in c.get("system", "")), None)
            
            if namaste_coding:
                # Validate NAMASTE code exists
                with get_db() as conn:
                    c = conn.cursor()
                    exists = c.execute("SELECT 1 FROM namaste_concepts WHERE code = ?",
                                      (namaste_coding["code"],)).fetchone()
                    if not exists:
                        validation_issues.append({
                            "severity": "error",
                            "entry": idx,
                            "message": f"Invalid NAMASTE code: {namaste_coding['code']}"
                        })
                    else:
                        validation_issues.append({
                            "severity": "information",
                            "entry": idx,
                            "message": f"Valid NAMASTE code: {namaste_coding['code']}"
                        })
    
    if any(issue["severity"] == "error" for issue in validation_issues):
        return JSONResponse(
            status_code=400,
            content={"issues": validation_issues}
        )
    
    # Store bundle
    bundle_id = f"bundle-{datetime.now().timestamp()}"
    with get_db() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO bundles (id, bundle_data, uploaded_by) VALUES (?, ?, ?)",
                 (bundle_id, json.dumps(bundle.dict()), username))
        conn.commit()
    
    return {
        "id": bundle_id,
        "status": "success",
        "message": "Bundle uploaded successfully",
        "validation": validation_issues
    }

@app.post("/fhir/Bundle/$validate")
async def validate_bundle(bundle: FHIRBundle):
    """Validate bundle without storing"""
    validation_issues = []
    
    for idx, entry in enumerate(bundle.entry):
        resource = entry.get("resource", {})
        if "code" in resource:
            codings = resource["code"].get("coding", [])
            namaste_coding = next((c for c in codings if "namaste" in c.get("system", "")), None)
            
            if namaste_coding:
                with get_db() as conn:
                    c = conn.cursor()
                    exists = c.execute("SELECT * FROM namaste_concepts WHERE code = ?",
                                      (namaste_coding["code"],)).fetchone()
                    if exists:
                        validation_issues.append({
                            "severity": "success",
                            "entry": idx,
                            "code": namaste_coding["code"],
                            "display": dict(exists)["display"]
                        })
                    else:
                        validation_issues.append({
                            "severity": "error",
                            "entry": idx,
                            "code": namaste_coding["code"],
                            "message": "Code not found in NAMASTE CodeSystem"
                        })
    
    return {"validation": validation_issues}

@app.get("/fhir/Bundle/{bundle_id}")
async def get_bundle(bundle_id: str, username: str = Depends(verify_token)):
    """Retrieve uploaded bundle"""
    with get_db() as conn:
        c = conn.cursor()
        bundle = c.execute("SELECT * FROM bundles WHERE id = ?", (bundle_id,)).fetchone()
        if not bundle:
            raise HTTPException(status_code=404, detail="Bundle not found")
        return json.loads(dict(bundle)["bundle_data"])

# Demo/Utility Endpoints
@app.get("/demo/generate-bundle")
async def generate_demo_bundle():
    """Generate a sample FHIR Bundle for testing"""
    return {
        "resourceType": "Bundle",
        "type": "transaction",
        "entry": [
            {
                "resource": {
                    "resourceType": "Patient",
                    "id": "patient-demo-001",
                    "name": [{"text": "Rajesh Kumar"}],
                    "gender": "male",
                    "birthDate": "1985-06-15"
                }
            },
            {
                "resource": {
                    "resourceType": "Observation",
                    "status": "final",
                    "code": {
                        "coding": [
                            {
                                "system": "http://namaste.gov.in/ayurveda",
                                "code": "AYU001",
                                "display": "Vata Dosha Imbalance"
                            },
                            {
                                "system": "http://id.who.int/icd11/mms",
                                "code": "XK7D2A",
                                "display": "Traditional Medicine Diagnosis"
                            }
                        ],
                        "text": "Vata aggravation with digestive disturbances"
                    },
                    "subject": {"reference": "Patient/patient-demo-001"},
                    "effectiveDateTime": datetime.now().isoformat()
                }
            }
        ]
    }

@app.post("/admin/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    """Upload NAMASTE CSV file"""
    content = await file.read()
    csv_content = content.decode('utf-8')
    load_namaste_csv(csv_content)
    return {"message": "CSV loaded successfully"}

@app.get("/demo/bundles/list")
async def list_bundles(username: str = Depends(verify_token)):
    """List all uploaded bundles"""
    with get_db() as conn:
        c = conn.cursor()
        bundles = c.execute("SELECT id, uploaded_by, uploaded_at FROM bundles").fetchall()
        return [dict(row) for row in bundles]

# Serve frontend
@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <html>
        <head>
            <title>FHIR NAMASTE Service</title>
        </head>
        <body>
            <h1>FHIR NAMASTE Terminology Service</h1>
            <p>API Documentation: <a href="/docs">/docs</a></p>
            <p>Frontend: <a href="/frontend.html">/frontend.html</a></p>
        </body>
    </html>
    """


@app.get("/frontend.html", response_class=HTMLResponse)
async def frontend():
    """Serve the frontend HTML file"""
    try:
        with open("frontend.html", "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        raise HTTPException(status_code=404, 
            detail="Frontend file not found. Make sure frontend.html is in the same directory as main.py")

@app.get("/favicon.ico")
async def favicon():
    """Return a simple response for favicon to prevent 404 errors"""
    return Response(content=b"", media_type="image/x-icon")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
    