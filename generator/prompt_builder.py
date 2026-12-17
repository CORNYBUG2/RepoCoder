class PromptBuilder:
    
    def build_prompt(self, query_code, retrieved_snippets):
        prompt_parts = []
        for snippet in retrieved_snippets:
            prompt_parts.append(f"# File: {snippet['file_path']}\n")
            for line in snippet["content"][:1200].rstrip().splitlines():
                prompt_parts.append(f"# {line}\n")
            prompt_parts.append("\n")

        prompt_parts.append(query_code.rstrip(" "))
        return "".join(prompt_parts)

    def build_completion_prompt(self, query_code):
        return (
            "Complete only the missing part of the code.\n"
            "Do not add anything else.\n\n"
            + query_code
        )

    def build_file_gen_prompt(self, instruction_text, target_file, file_tree, retrieved_snippets):
        parts = [
            "You are RepoCoder, a repository-aware Python coding agent.\n",
            "Write complete, runnable Python code for the requested file that integrates cleanly with existing repository modules.\n",
            "Output ONLY valid Python code (no markdown backticks, no explanations).\n\n",
            f"### REPOSITORY FILE TREE\n{file_tree}\n\n",
            "### RETRIEVED REPOSITORY CONTEXT\n",
        ]
        for snippet in retrieved_snippets:
            parts.append(f"\n# File: {snippet['file_path']}\n")
            parts.append(snippet["content"][:1500].rstrip())
            parts.append("\n")

        parts.append(f"\n### TARGET FILE TO WRITE: {target_file}\n")
        parts.append(f"### USER REQUEST: {instruction_text.strip()}\n")
        parts.append("### PYTHON CODE:\n")
        return "".join(parts)