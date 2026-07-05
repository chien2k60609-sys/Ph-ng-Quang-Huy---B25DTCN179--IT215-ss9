from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Optional, Any

app = FastAPI()

flights_db = [
    {"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled"},
    {"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "scheduled"}
]

class FlightCreateS(BaseModel):
    flight_number: str = Field(..., min_length=5, max_length=10)
    destination: str = Field(..., min_length=1)
    available_seats: int = Field(..., ge=1)

class Response(BaseModel):
    statusCode: int
    message: str
    data: Optional[Any] = None
    error: Optional[str] = None
    path: str

@app.get("/flights", response_model=Response)
async def get_flights(request: Request, status: Optional[str] = None):
    filtered_flights = flights_db
    if status:
        filtered_flights = [f for f in flights_db if f["status"] == status]
    
    return Response(
        statusCode=200,
        message="Lấy danh sách chuyến bay thành công",
        data=flights_db,
        error=None,
        path=request.url.path
    )

@app.post("/flights", response_model=Response, status_code=201)
async def create_flight(request: Request, flight_data: FlightCreateS):
    for i in flights_db:
        if i["flight_number"] == flight_data.flight_number:
            raise HTTPException(
                status_code=400,
                detail="Số hiệu chuyến bay đã tồn tại"
            )
    
    new_id = max([i["id"] for i in flights_db]) + 1 if flights_db else 1
    new_flight = {
        "id": new_id,
        "flight_number": flight_data.flight_number,
        "destination": flight_data.destination,
        "available_seats": flight_data.available_seats,
        "status": "scheduled"
    }
    flights_db.append(new_flight)
    
    return Response(
        statusCode=201,
        message="Khởi tạo chuyến bay mới thành công",
        data=new_flight,
        error=None,
        path=request.url.path
    )

@app.delete("/flights/{flight_id}", response_model=Response)
async def delete_flight(request: Request, flight_id: int):
    target_flight = None
    for i in flights_db:
        if i["id"] == flight_id:
            target_flight = i
            break
            
    if target_flight is None:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy mã chuyến bay để hủy"
        )
        
    flights_db.remove(target_flight)
    return Response(
        statusCode=200,
        message="Hủy chuyến bay thành công",
        data=None,
        error=None,
        path=request.url.path
    )