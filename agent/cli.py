import httpx
import typer
from rich.console import Console
from rich.prompt import Prompt

from agent.client import GroqChatClient
from agent.logger import ConversationLogger
from agent.loop import AgentLoop
from config.settings import get_settings

app = typer.Typer(add_completion=False, no_args_is_help=False)
console = Console()


def _verify_api(base_url: str) -> None:
    try:
        response = httpx.get(f"{base_url.rstrip('/')}/inventory", timeout=5.0)
        response.raise_for_status()
    except httpx.HTTPError as exc:
        console.print(
            "[bold red]Inventory API is not reachable.[/bold red] "
            f"Start it with `uvicorn api.app:app --reload`.\nDetails: {exc}"
        )
        raise typer.Exit(code=1) from exc


@app.callback(invoke_without_command=True)
def chat() -> None:
    """Start the conversational inventory agent."""
    settings = get_settings()
    _verify_api(settings.api_base_url)

    logger = ConversationLogger(settings.conversation_log_path)
    chat_client = GroqChatClient(settings)
    agent = AgentLoop(
        chat_client=chat_client,
        logger=logger,
        api_base_url=settings.api_base_url,
    )

    console.print(
        "[bold green]AI Inventory Agent[/bold green] — type 'exit' or 'quit' to leave."
    )

    while True:
        user_input = Prompt.ask("[bold cyan]You[/bold cyan]")
        if user_input.strip().lower() in {"exit", "quit"}:
            console.print("[dim]Goodbye.[/dim]")
            break

        result = agent.run_turn(user_input)
        for table in result.tables:
            console.print(table)
        if result.message:
            console.print(f"[bold magenta]Agent[/bold magenta]: {result.message}")
