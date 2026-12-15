from rich.console import Console
from rich.markdown import Markdown
from rich.prompt import Prompt
from .config import Config
from .memory import Memory
from .router import Router

SYSTEM = {"role": "system", "content": "You are Caesar, a helpful and precise AI assistant. Be honest about uncertainty and never claim actions you did not perform."}

def main():
    console = Console()
    config = Config()
    try:
        config.validate()
    except ValueError as exc:
        console.print(f"[red]Configuration error:[/red] {exc}")
        return 2
    memory, router, session = Memory(config.history_path), Router(config), "default"
    console.print("[bold cyan]Caesar AI[/bold cyan] — type /exit to quit, /clear to clear this session.")
    while True:
        try:
            prompt = Prompt.ask("[bold green]You[/bold green]")
        except (EOFError, KeyboardInterrupt):
            console.print("\nGoodbye.")
            break
        if prompt.strip() == "/exit":
            break
        if prompt.strip() == "/clear":
            memory.sessions[session] = []
            memory.save()
            console.print("[yellow]Session cleared.[/yellow]")
            continue
        if not prompt.strip():
            continue
        try:
            answer = router.chat([SYSTEM] + memory.messages(session) + [{"role": "user", "content": prompt}])
            memory.append("user", prompt, session)
            memory.append("assistant", answer, session)
            console.print(Markdown(answer))
        except Exception as exc:
            console.print(f"[red]Error:[/red] {exc}")
    return 0
