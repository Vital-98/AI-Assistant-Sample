# FHIR NAMASTE Terminology Microservice

A lightweight FHIR R4-compliant terminology service for Ayurveda (NAMASTE) with ICD-11 Traditional Medicine mapping, built to India's 2016 EHR Standards

# Setup
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run
python main.py

# Access
# Frontend: http://localhost:8000/frontend.html
# API Docs: http://localhost:8000/docs


## API Endpoints
| `/fhir/CodeSystem/namaste` | GET | Get NAMASTE codes |
| `/fhir/ValueSet/$expand` | GET | Search/autocomplete |
| `/fhir/ConceptMap/$translate` | POST | Translate to ICD-11 |
| `/fhir/Bundle` | POST | Upload bundle (auth required) |
| `/auth/login` | POST | Login |
| `/auth/register` | POST | Register user |

## Usage Example

```python
# Search codes
curl "http://localhost:8000/fhir/ValueSet/\$expand?filter=vata"

# Translate
curl -X POST "http://localhost:8000/fhir/ConceptMap/\$translate" \
  -H "Content-Type: application/json" \
  -d '{"code": "AYU001", "system": "http://namaste.gov.in/ayurveda"}'
```

## Configuration

**Optional:** Configure ICD-11 API credentials in `main.py`:
```python
ICD11_CLIENT_ID = "your_client_id"
ICD11_CLIENT_SECRET = "your_secret"
```
Register at: https://icd.who.int/icdapi
