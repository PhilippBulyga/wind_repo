from fastapi import APIRouter, Depends, HTTPException, File, UploadFile
from aiohttp import ClientSession
import os
import shutil
from uuid import uuid4

from src.api.service.weatherService import WeatherService
from src.api.service.routerService import RouterService
from src.api.service.detectionService import DetectionService

from src.api.modules.weatherModule import WeatherRequest, WeatherResponse
from src.api.modules.routerModule import RouteRequestACO, RouteRequestGA, TurbinePathResponse

router = APIRouter(prefix="/api", tags=["api"])

UPLOAD_DIR = "./uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload")
async def upload_file(file: UploadFile = File(...), request_id: str = None):
    if not file.filename.endswith(".kml"):
        raise HTTPException(status_code=400, detail="File must be a .kml file")

    unique_filename = f"{uuid4()}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    existing_files = [f for f in os.listdir(UPLOAD_DIR) if f.endswith(file.filename)]
    if existing_files:
        existing_file = existing_files[0]
        existing_file_path = os.path.join(UPLOAD_DIR, existing_file)
        return {"file_path": existing_file_path}

    try:
        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        return {"file_path": file_path}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")
async def get_http_session():
    async with ClientSession() as session:
        yield session

@router.post("/weather")
async def get_weather(request: WeatherRequest, session: ClientSession = Depends(get_http_session)):
    try:
        weather_data = await WeatherService.get_weather_data(
            location_name=request.location_name,
            forecast_hours=request.forecast_hours,
            session=session
        )
        response = WeatherResponse(**weather_data)
        return response
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")
    
@router.post("/dronepath_aco", response_model=TurbinePathResponse)
def get_optimized_path_aco(request: RouteRequestACO):
    try:
        drone_path, path_lengthM = RouterService.get_optimized_path(
            kml_file=request.kml_file,
            height=request.height,
            optimizer=request.optimizer,
            start=request.start,
            num_ants=request.num_ants,
            max_iter=request.max_iter,
            alpha=request.alpha,
            beta=request.beta,
            rho=request.rho,
            q=request.q,
            theta_max=request.theta_max
        )

        response = TurbinePathResponse(
            turbines=drone_path["turbines"],
            path=drone_path["path"],
            path_length_meters=path_lengthM
        )
        return response
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")

@router.post("/dronepath_ga", response_model=TurbinePathResponse)
def get_optimized_path_ga(request: RouteRequestGA):
    try:
        drone_path, path_lengthM = RouterService.get_optimized_path(
            kml_file=request.kml_file,
            height=request.height,
            optimizer=request.optimizer,
            start=request.start,
            max_iter=request.max_iter,
            alpha=request.alpha,
            beta=request.beta,
            mutation_rate=request.mutation_rate,
            crossover_rate=request.crossover_rate,
            pop_size=request.pop_size,
            max_gen=request.max_gen,
            theta_max=request.theta_max
        )

        response = TurbinePathResponse(
            turbines=drone_path["turbines"],
            path=drone_path["path"],
            path_length_meters=path_lengthM
        )
        return response
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")
    
@router.post("/detect")
async def detect_defects(file: UploadFile = File(...)):
    try:
        image_data = await file.read()
        
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="Файл должен быть изображением")
        
        processed_image_base64 = DetectionService.detect_defects(image_data)
        
        return {
            "success": True,
            "processed_image": processed_image_base64,
            "message": "Детекция завершена успешно"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка обработки: {str(e)}")