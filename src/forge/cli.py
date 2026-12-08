
"""Command-line interface for FORGE."""

import typer
from rich.console import Console
from rich.panel import Panel

from forge.config import ForgeSettings
from forge.orchestrator.crew import create_repository_crew
from forge.tools.factory import create_tool_registry

app = typer.Typer(
    name="forge",
    help="FORGE - Agentic AI Coding Assistant",
    add_completion=False,
)

console = Console()


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    prompt: str | None = typer.Option(
        None,
        "-p",
        "--prompt",
        help="Run FORGE with a natural language task.",
    ),
) -> None:
    """FORGE: An AI-powered coding assistant."""

    if ctx.invoked_subcommand is not None:
        return

    if not prompt:
        console.print(
            Panel(
                "[bold cyan]Welcome to FORGE[/bold cyan]\n"
                "Your Agentic AI Coding Assistant\n\n"
                "Usage: [bold]forge -p \"Your task\"[/bold]\n"
                "Example: [dim]forge -p \"Explain this repository\"[/dim]",
                title="FORGE",
                border_style="cyan",
            )
        )
        return

    settings = ForgeSettings()
    workspace_root = settings.get_workspace_root()

    if not workspace_root.is_dir():
        console.print(
            f"[red]Error:[/red] Workspace does not exist: {workspace_root}"
        )
        raise typer.Exit(code=1)

    console.print(
        Panel(
            f"[bold cyan]Task:[/bold cyan] {prompt}\n"
            f"[bold]Workspace:[/bold] {workspace_root}\n"
            "[yellow]Mode: Read-only repository analysis[/yellow]",
            title="FORGE",
            border_style="cyan",
        )
    )

    try:
        registry = create_tool_registry(workspace_root)

        crew = create_repository_crew(
            registry=registry,
            user_task=prompt,
        )

        console.print("\n[cyan]Analyzing repository...[/cyan]\n")

        result = crew.kickoff()

        console.print(
            Panel(
                str(result),
                title="FORGE Analysis",
                border_style="green",
            )
        )

    except KeyboardInterrupt:
        console.print("\n[yellow]Execution cancelled by user.[/yellow]")
        raise typer.Exit(code=130) from None

    except (ValueError, OSError, RuntimeError, ImportError) as exc:
        console.print(
            f"\n[red]FORGE execution failed.[/red] "
            f"Error type: {type(exc).__name__}"
        )
        console.print(
            "[dim]Check your API configuration, account access, "
            "network connection, and application logs.[/dim]"
        )
        raise typer.Exit(code=1) from None


if __name__ == "__main__":
    app()
