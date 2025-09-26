from io import StringIO
import contextlib

class CodeExecutor:
    @staticmethod
    def execute_code(code: str, language: str = "python") -> str:
        if language.lower() != "python":
            return f"Error: Only Python execution is supported currently"

        try:
            output_buffer = StringIO()

            with contextlib.redirect_stdout(output_buffer):
                with contextlib.redirect_stderr(output_buffer):
                    exec(code, {"__builtins__": __builtins__})

            output = output_buffer.getvalue()
            return f"Code executed successfully:\n{output}" if output else "Code executed successfully (no output)"
        except Exception as e:
            return f"Error executing code: {str(e)}"