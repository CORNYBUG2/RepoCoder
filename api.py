from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from iterative.iteration_controller import IterationController
from generator.prompt_builder import PromptBuilder
from generator.llm_generator import LLMGenerator

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

retriever = None
builder = PromptBuilder()
generator = LLMGenerator()

controller = IterationController(
    retriever,
    builder,
    generator,
    mode="completion"
)

class CodeRequest(BaseModel):
    code: str

@app.post("/suggest")
def suggest(req: CodeRequest):

    suggestion = controller.run(req.code)

    return {
        "suggestion": suggestion
    }

@app.get("/")
def root():
    return {"message": "RepoCoder API running"}