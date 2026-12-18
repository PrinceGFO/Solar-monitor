# Solar Monitor API + BMS - WEC Power
By Prince Gabriel Femi Oyewale - Elegushi, Lagos

FastAPI backend for solar panels + Battery Management System.

## Run
pip install -r requirements.txt
uvicorn main:app --reload --port 8000

## Endpoints
- GET / - Dashboard
- GET /health
- GET /panels
- GET /readings?panel_id=1
- POST /readings
- DELETE /readings/last?panel_id=1
- GET /panels/{id}/total
- GET /panels/{id}/daily
- GET /bms/status