import os
from typing import Optional
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from generator.llm_generator import LLMGenerator
from generator.prompt_builder import PromptBuilder
from iterative.iteration_controller import IterationController
from repository.sliding_window import SlidingWindowChunker
from retriever.dense_retriever import DenseRetriever
from sandbox_executor import E2BWorkspaceManager

load_dotenv()

app = FastAPI(title="RepoCoder Sandboxed API")
INTERNAL_SECRET = os.getenv("INTERNAL_API_SECRET", "")

workspace_mgr = E2BWorkspaceManager()
builder = PromptBuilder()
generator = LLMGenerator()
chunker = SlidingWindowChunker(window_size=20, step_size=10)


def verify_secret(x_internal_secret: Optional[str]):
    if INTERNAL_SECRET and x_internal_secret != INTERNAL_SECRET:
        raise HTTPException(status_code=401, detail="Unauthorized internal caller")


def build_sandbox_retriever(sandbox_id: str):
    files_map = workspace_mgr.read_all_files(sandbox_id)
    scanned = [
        {
            "file_path": path,
            "content": content,
            "lines": content.splitlines(),
        }
        for path, content in files_map.items()
        if path.endswith(".py")
    ]
    snippets = chunker.chunk_repository(scanned)
    file_tree = "\n".join(sorted(files_map.keys()))
    return DenseRetriever(snippets), file_tree


class InitRequest(BaseModel):
    files: dict[str, str] = {
        "utils/math_ops.py": "def moving_average(values: list[float], window: int) -> list[float]:\n    return [sum(values[i:i+window]) / window for i in range(len(values) - window + 1)]\n",
        "main.py": "from utils.math_ops import moving_average\n\nif __name__ == '__main__':\n    print(moving_average([10, 20, 30, 40], 2))\n",
    }


class GenerateRunRequest(BaseModel):
    sandbox_id: str
    prompt: str
    target_file: str = "generated_task.py"
    run_command: Optional[str] = None


class CompleteRequest(BaseModel):
    sandbox_id: str
    code: str


@app.post("/session/init")
def init_session(req: InitRequest, x_internal_secret: Optional[str] = Header(None)):
    verify_secret(x_internal_secret)
    return workspace_mgr.create_workspace(req.files)


@app.post("/complete")
def inline_complete(req: CompleteRequest, x_internal_secret: Optional[str] = Header(None)):
    verify_secret(x_internal_secret)
    retriever, _ = build_sandbox_retriever(req.sandbox_id)
    controller = IterationController(retriever, builder, generator, mode="completion")
    return {"suggestion": controller.run(req.code)}


@app.post("/generate-and-run")
def generate_and_run(req: GenerateRunRequest, x_internal_secret: Optional[str] = Header(None)):
    verify_secret(x_internal_secret)
    retriever, file_tree = build_sandbox_retriever(req.sandbox_id)
    controller = IterationController(retriever, builder, generator, max_iterations=2, mode="rag")

    generated_code = controller.run_file_generation(
        user_prompt=req.prompt,
        target_file=req.target_file,
        file_tree=file_tree,
    )

    return workspace_mgr.write_and_execute(
        sandbox_id=req.sandbox_id,
        target_file=req.target_file,
        code=generated_code,
        run_cmd=req.run_command,
    )