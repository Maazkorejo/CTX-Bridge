from pathlib import Path
from typing import Optional
import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ctx_tool import __version__
from ctx_tool.config import find_ctx_root, init_ctx_dir, is_initialized, load_config, save_config
from ctx_tool.detector import detect_project_type
from ctx_tool.exporter import export_chat_context, export_context
from ctx_tool.git_utils import get_branch, get_git_status, get_recent_commits, get_repo
from ctx_tool.session import get_entries, log_entry, reset_session
import pyperclip

console = Console()


@click.group(invoke_without_command=True)
@click.version_option(version=__version__, prog_name="ctx-bridge")
@click.pass_context
def cli(ctx):
    """ctx-bridge (`bridge`): AI Context Handoff CLI Tool for AI coding assistants."""
    if ctx.invoked_subcommand is None:
        console.print(
            Panel.fit(
                "[bold cyan]ctx-bridge[/bold cyan] — AI Coding Context Handoff Tool\n\n"
                "Commands:\n"
                "  [green]ctx-bridge chat[/green]   (or [green]bridge chat[/green])     Format web chat code & notes into handoff prompt\n"
                "  [green]ctx-bridge init[/green]   (or [green]bridge init[/green])     Initialize context tracking\n"
                "  [green]ctx-bridge log[/green]    (or [green]bridge log[/green])      Add progress note to session log\n"
                "  [green]ctx-bridge status[/green] (or [green]bridge status[/green])   Show project tracking overview\n"
                "  [green]ctx-bridge export[/green] (or [green]bridge export[/green])   Export repo handoff to clipboard & markdown\n"
                "  [green]ctx-bridge reset[/green]  (or [green]bridge reset[/green])    Clear progress log for a fresh session\n\n"
                "Run [bold yellow]ctx-bridge --help[/bold yellow] for detailed usage options.",
                title="ctx-bridge CLI",
            )
        )


@cli.command("init")
@click.option("--name", "-n", help="Project name override")
def init_cmd(name: Optional[str]):
    """Initialize context tracking (.ctx directory and default config)."""
    root = Path.cwd().resolve()
    proj_name = name or root.name
    proj_type, _ = detect_project_type(root)

    ctx_dir, config = init_ctx_dir(project_name=proj_name, project_type=proj_type, root=root)
    console.print(f"[bold green]✓[/bold green] Context tracking initialized in [bold]{root}[/bold]")
    console.print(f"  Project: [cyan]{proj_name}[/cyan] ({proj_type})")
    console.print(f"  Config: [dim]{ctx_dir / 'config.json'}[/dim]")
    console.print(f"  Log:    [dim]{ctx_dir / 'progress.md'}[/dim]")


@cli.command("log")
@click.argument("message", required=True)
def log_cmd(message: str):
    """Add a progress note to the current session log."""
    root = find_ctx_root()
    if not root:
        console.print("[bold red]Error:[/bold red] .ctx repository not initialized. Run [yellow]ctx init[/yellow] first.")
        return

    success = log_entry(message, root=root)
    if success:
        console.print(f"[bold green]📝 Logged:[/bold green] {message}")
    else:
        console.print("[bold red]Failed to write log entry.[/bold red]")


@cli.command("status")
def status_cmd():
    """Display project context status, git state, and session log summary."""
    root = find_ctx_root()
    if not root:
        console.print("[bold yellow]Notice:[/bold yellow] .ctx repository not initialized in this directory.")
        return

    config = load_config(root)
    repo = get_repo(root)
    branch = get_branch(repo)
    status = get_git_status(repo)
    entries = get_entries(root)

    table = Table(title=f"📊 Context Status — {config.get('project_name', root.name)}")
    table.add_column("Property", style="cyan")
    table.add_column("Value", style="bold white")

    table.add_row("Root Directory", str(root))
    table.add_row("Project Type", config.get("project_type", "Unknown"))
    table.add_row("Git Branch", branch)
    table.add_row("Staged Files", str(len(status["staged"])))
    table.add_row("Unstaged Files", str(len(status["unstaged"])))
    table.add_row("Untracked Files", str(len(status["untracked"])))
    table.add_row("Logged Entries", str(len(entries)))
    table.add_row("Template", config.get("template", "generic"))

    console.print(table)

    if entries:
        console.print("\n[bold]Recent Session Logs:[/bold]")
        for entry in entries[-5:]:
            console.print(f"  {entry}")


@cli.command("export")
@click.option("--template", "-t", type=click.Choice(["generic", "cursor", "copilot", "claude", "chatgpt"]), help="AI assistant template preset")
@click.option("--no-clipboard", is_flag=True, help="Do not copy export to clipboard")
@click.option("--no-file", is_flag=True, help="Do not save export markdown file")
@click.option("--stdout", is_flag=True, help="Print exported markdown to stdout")
def export_cmd(template: Optional[str], no_clipboard: bool, no_file: bool, stdout: bool):
    """Generate handoff markdown, copy to clipboard, and save snapshot file."""
    root = find_ctx_root()
    if not root:
        # Auto-init if not initialized
        init_ctx_dir(project_name=Path.cwd().name, project_type=detect_project_type()[0])
        root = Path.cwd()

    markdown_text, out_file, clipboard_ok = export_context(
        template_name=template or "generic",
        root_path=root,
        save_to_file=not no_file,
        copy_to_clipboard=not no_clipboard,
    )

    if stdout:
        console.print(markdown_text)
        return

    console.print("\n[bold green]🚀 Context Export Complete![/bold green]\n")

    if not no_clipboard:
        if clipboard_ok:
            console.print("  [bold green]📋 Copied to Clipboard![/bold green] Ready to paste into your AI assistant.")
        else:
            console.print("  [yellow]⚠️ Could not access system clipboard. Export was generated below.[/yellow]")

    if out_file and not no_file:
        console.print(f"  [bold blue]💾 Snapshot Saved:[/bold blue] [dim]{out_file}[/dim]")

    console.print("\n[dim]Tip: Open your new AI chat window and press Ctrl+V / Cmd+V to paste handoff context.[/dim]")


@cli.command("reset")
@click.confirmation_option(prompt="Are you sure you want to clear current session logs?")
def reset_cmd():
    """Reset session progress log."""
    root = find_ctx_root()
    if not root:
        console.print("[bold red]Error:[/bold red] .ctx repository not initialized.")
        return

    if reset_session(root):
        console.print("[bold green]✓ Session progress log reset successfully.[/bold green]")
    else:
        console.print("[bold red]Failed to reset session log.[/bold red]")


@cli.command("chat")
@click.option("--goal", "-g", help="Project or task description goal")
@click.option("--code", "-c", help="Code snippet or context notes")
@click.option("--task", "-k", help="Next task / where you left off")
@click.option("--from-clipboard", "-i", is_flag=True, help="Automatically grab raw copied text/code from clipboard")
@click.option("--template", "-t", type=click.Choice(["generic", "cursor", "copilot", "claude", "chatgpt"]), help="AI assistant template preset")
@click.option("--stdout", is_flag=True, help="Print handoff directly to stdout without panel")
def chat_cmd(
    goal: Optional[str],
    code: Optional[str],
    task: Optional[str],
    from_clipboard: bool,
    template: Optional[str],
    stdout: bool,
):
    """Format web chat code & notes into a paste-ready AI handoff prompt."""
    target_template = template or "claude"

    goal_val = goal or ""
    code_val = code or ""
    task_val = task or ""

    if from_clipboard:
        try:
            cb_content = pyperclip.paste()
            if cb_content and cb_content.strip():
                code_val = cb_content.strip()
                console.print("[bold green]✓ Imported code/text from system clipboard.[/bold green]")
        except Exception:
            console.print("[yellow]⚠️ Could not access system clipboard.[/yellow]")

    # Interactive prompt if no inputs given
    if not goal_val and not code_val and not task_val and not from_clipboard and not stdout:
        console.print(
            Panel.fit(
                "[bold cyan]🌐 Web Chat AI Handoff Builder[/bold cyan]\n"
                "Build a paste-ready handoff prompt from your web browser chat session.",
                title="bridge chat",
            )
        )
        goal_val = click.prompt("🎯 What is your project goal / topic?", default="", show_default=False)

        use_cb = click.confirm("📋 Copy code/text from system clipboard?", default=True)
        if use_cb:
            try:
                code_val = pyperclip.paste()
                if code_val:
                    console.print("[dim]Imported clipboard text successfully.[/dim]")
            except Exception:
                pass

        if not code_val:
            code_val = click.prompt("💻 Paste latest code snippet or context notes", default="", show_default=False)

        task_val = click.prompt("📍 Next task / Where did you leave off?", default="", show_default=False)

    markdown_text, clipboard_ok = export_chat_context(
        goal=goal_val,
        code_or_context=code_val,
        next_task=task_val,
        template_name=target_template,
        copy_to_clipboard=True,
    )

    if stdout:
        console.print(markdown_text)
        return

    console.print("\n[bold green]🚀 Web Chat Handoff Ready![/bold green]\n")
    if clipboard_ok:
        console.print("  [bold green]📋 Copied to Clipboard![/bold green] Paste (`Ctrl+V`) into your new AI chat window.")
    else:
        console.print("  [yellow]⚠️ Clipboard copy unavailable. Copy the markdown below manually:[/yellow]")

    console.print("\n" + Panel(markdown_text, title="Handoff Prompt Preview", border_style="cyan"))

