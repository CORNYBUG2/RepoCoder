from iterative.query_constructor import QueryConstructor
from iterative.stopping_criterion import StoppingCriterion


class IterationController:
    def __init__(
        self,
        retriever,
        prompt_builder,
        generator,
        max_iterations=2,
        top_k=3,
        max_tokens=256,
        temperature=0.0,
        mode="rag",
    ):
        self.retriever = retriever
        self.prompt_builder = prompt_builder
        self.generator = generator
        self.query_constructor = QueryConstructor()
        self.stopping_criterion = StoppingCriterion(max_iterations=max_iterations)
        self.top_k = top_k
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.mode = mode

    def run(self, query_code):
        if self.mode == "completion":
            if self.retriever is not None:
                results = self.retriever.retrieve(query_code, top_k=self.top_k)
                prompt = self.prompt_builder.build_prompt(query_code, results)
            else:
                prompt = self.prompt_builder.build_completion_prompt(query_code)

            output = self.generator.generate(
                prompt,
                max_tokens=32,
                temperature=0.0,
                multiline=False,
            )
            if "###" in output:
                output = output.split("###", 1)[0]
            return output.strip()

        previous_output = None
        current_query = query_code
        current_output = ""

        for iteration in range(1, self.stopping_criterion.max_iterations + 1):
            search_query = current_query + " python function implementation logic return"
            results = self.retriever.retrieve(search_query, top_k=self.top_k)
            prompt = self.prompt_builder.build_prompt(current_query, results)

            current_output = self.generator.generate(
                prompt,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                multiline=True,
            )

            if self.stopping_criterion.should_stop(iteration, previous_output, current_output):
                break

            previous_output = current_output
            current_query = self.query_constructor.construct_query(query_code, current_output)

        return current_output.strip()

    def run_file_generation(self, user_prompt, target_file, file_tree):
        search_query = f"{target_file} {user_prompt}"
        current_output = ""

        for _ in range(self.stopping_criterion.max_iterations):
            results = self.retriever.retrieve(search_query, top_k=self.top_k) if self.retriever else []
            prompt = self.prompt_builder.build_file_gen_prompt(
                instruction_text=user_prompt,
                target_file=target_file,
                file_tree=file_tree,
                retrieved_snippets=results,
            )
            current_output = self.generator.generate(
                prompt,
                max_tokens=256,
                temperature=self.temperature,
                multiline=True,
            )
            if current_output.startswith("```"):
                lines = current_output.splitlines()
                current_output = "\n".join(
                    line for line in lines if not line.strip().startswith("```")
                ).strip()

            if "### PYTHON CODE:" in current_output:
                current_output = current_output.split("### PYTHON CODE:", 1)[1].strip()

            for marker in ("### OUTPUT:", "### TARGET FILE", "### USER REQUEST:", "### END"):
                if marker in current_output:
                    before = current_output.split(marker, 1)[0].strip()
                    if before:
                        current_output = before

            search_query = f"{user_prompt}\n{current_output[:400]}"

        return current_output