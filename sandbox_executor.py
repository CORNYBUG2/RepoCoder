import os
from e2b_code_interpreter import Sandbox


class E2BWorkspaceManager:
    def __init__(self):
        self.active_sandboxes = {}

    def create_workspace(self, repo_files: dict[str, str]) -> dict:
        sandbox = Sandbox.create(timeout=600)
        sandbox.commands.run("mkdir -p /home/user/repo")

        for rel_path, content in repo_files.items():
            clean_path = rel_path.lstrip("/").replace("..", "")
            full_path = f"/home/user/repo/{clean_path}"
            parent_dir = os.path.dirname(full_path)
            if parent_dir:
                sandbox.commands.run(f"mkdir -p '{parent_dir}'")
            sandbox.files.write(full_path, content)

        self.active_sandboxes[sandbox.sandbox_id] = sandbox
        return {
            "sandbox_id": sandbox.sandbox_id,
            "files": self.list_files(sandbox.sandbox_id),
        }

    def get_sandbox(self, sandbox_id: str) -> Sandbox:
        if sandbox_id in self.active_sandboxes:
            return self.active_sandboxes[sandbox_id]
        sandbox = Sandbox.connect(sandbox_id)
        self.active_sandboxes[sandbox_id] = sandbox
        return sandbox

    def list_files(self, sandbox_id: str) -> list[str]:
        sandbox = self.get_sandbox(sandbox_id)
        res = sandbox.commands.run(
            "find /home/user/repo -type f -not -path '*/.*' | sed 's|^/home/user/repo/||'"
        )
        return [line.strip() for line in res.stdout.splitlines() if line.strip()]

    def read_all_files(self, sandbox_id: str) -> dict[str, str]:
        sandbox = self.get_sandbox(sandbox_id)
        files = {}
        for rel_path in self.list_files(sandbox_id):
            if rel_path.endswith((".py", ".txt", ".md", ".json", ".yaml", ".yml")):
                files[rel_path] = sandbox.files.read(f"/home/user/repo/{rel_path}")
        return files

    def write_and_execute(self, sandbox_id: str, target_file: str, code: str, run_cmd: str = None) -> dict:
        sandbox = self.get_sandbox(sandbox_id)
        clean_path = target_file.lstrip("/").replace("..", "")
        full_path = f"/home/user/repo/{clean_path}"

        parent_dir = os.path.dirname(full_path)
        if parent_dir:
            sandbox.commands.run(f"mkdir -p '{parent_dir}'")

        sandbox.files.write(full_path, code)

        cmd = run_cmd or f"cd /home/user/repo && python3 '{clean_path}'"
        exec_res = sandbox.commands.run(cmd, timeout=30)

        return {
            "target_file": clean_path,
            "code": code,
            "exit_code": exec_res.exit_code,
            "stdout": exec_res.stdout,
            "stderr": exec_res.stderr,
            "files": self.list_files(sandbox_id),
        }