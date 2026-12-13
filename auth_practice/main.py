from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from routes import auth_router


app = FastAPI(
    title="Auth Practice API",
    description="Module auth tách riêng để thực hành",
    version="0.1.0",
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    errors = exc.errors()
    first_error = errors[0]

    field_name = ".".join([str(loc) for loc in first_error["loc"] if loc != "body"])
    error_type = first_error["type"]

    if error_type == "string_too_short":
        min_len = first_error["ctx"].get("min_length", 6)
        msg = f"Trường '{field_name}' phải có ít nhất {min_len} ký tự."
    elif error_type == "value_error.missing":
        msg = f"Trường '{field_name}' không được để trống."
    elif error_type == "value_error.email":
        msg = "Định dạng Email không hợp lệ, vui lòng kiểm tra lại."
    else:
        msg = f"Dữ liệu trường '{field_name}' không hợp lệ."

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"detail": msg},
    )


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)


@app.get("/")
def read_root():
    return {
        "status": "healthy",
        "message": "Auth Practice Backend đang chạy!",
    }

if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)