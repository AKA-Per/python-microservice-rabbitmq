import fastapi as _fastapi
import models as _models
import logging

from routes import router as AuthRouter

        

app = _fastapi.FastAPI()
logging.basicConfig(level=logging.INFO)
_models.Base.metadata.create_all(_models.engine)


app.include_router(AuthRouter)

if __name__ == '__main__':
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=5000, reload=True)