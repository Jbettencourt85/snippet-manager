"""CLI interface for snippet manager."""

import click
import pyperclip
from snippets.database import Database
from snippets.utils import (
    display_snippet, display_snippet_list, get_multiline_input, console,
    parse_variables, prompt_for_variables, substitute_variables
)


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """Code Snippet Manager - Organize and search your code snippets."""
    pass


@cli.command()
@click.option("--title", "-t", prompt="Title", help="Snippet title")
@click.option("--description", "-d", default="", help="Snippet description")
@click.option("--language", "-l", prompt="Language", help="Programming language")
@click.option("--tags", "-T", default="", help="Comma-separated tags")
@click.option("--code", "-c", help="Code content (if not provided, will prompt for multiline input)")
def add(title: str, description: str, language: str, tags: str, code: str):
    """Add a new snippet."""
    if not code:
        code = get_multiline_input()

    if not code.strip():
        console.print("[red]Error: Code cannot be empty.[/red]")
        return

    tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()]

    db = Database()
    try:
        snippet_id = db.add_snippet(title, description, code, language, tag_list)
        console.print(f"[green]Snippet #{snippet_id} added successfully![/green]")
    finally:
        db.close()


@cli.command()
@click.option("--language", "-l", help="Filter by language")
@click.option("--tags", "-t", help="Filter by tags (comma-separated, shows snippets with ALL tags)")
@click.option("--limit", default=50, help="Maximum number of snippets to display")
def list(language: str, tags: str, limit: int):
    """List all snippets."""
    tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()] if tags else None

    db = Database()
    try:
        snippets = db.list_snippets(language=language, tags=tag_list)
        if limit:
            snippets = snippets[:limit]
        display_snippet_list(snippets)
    finally:
        db.close()


@cli.command()
@click.argument("snippet_id", type=int)
@click.option("--copy", "-c", is_flag=True, help="Copy code to clipboard")
@click.option("--sub", "-s", is_flag=True, help="Substitute variables before displaying/copying")
def view(snippet_id: int, copy: bool, sub: bool):
    """View a snippet by ID."""
    db = Database()
    try:
        snippet = db.get_snippet(snippet_id)
        if not snippet:
            console.print(f"[red]Snippet #{snippet_id} not found.[/red]")
            return

        code_to_display = snippet.code

        if sub:
            # Parse and substitute variables
            variables = parse_variables(snippet.code)
            if variables:
                values = prompt_for_variables(variables)
                code_to_display = substitute_variables(snippet.code, values)
                console.print("[dim]Variables substituted[/dim]\n")
            else:
                console.print("[yellow]No variables found in snippet.[/yellow]\n")

        # Display snippet with potentially substituted code
        if sub:
            # Show just the substituted code
            console.print(f"\n[bold cyan]#{snippet.id} - {snippet.title}[/bold cyan]")
            if snippet.description:
                console.print(f"[dim]{snippet.description}[/dim]")
            from rich.syntax import Syntax
            from rich.panel import Panel
            syntax = Syntax(code_to_display, snippet.language, theme="monokai", line_numbers=False)
            console.print("\n")
            console.print(Panel(syntax, border_style="green"))
        else:
            display_snippet(snippet)

        if copy:
            pyperclip.copy(code_to_display)
            console.print("\n[green]Code copied to clipboard![/green]")
    finally:
        db.close()


@cli.command()
@click.argument("query")
def search(query: str):
    """Search snippets using full-text search."""
    db = Database()
    try:
        snippets = db.search_snippets(query)
        display_snippet_list(snippets)
    finally:
        db.close()


@cli.command()
@click.argument("snippet_id", type=int)
@click.option("--title", "-t", help="New title")
@click.option("--description", "-d", help="New description")
@click.option("--language", "-l", help="New language")
@click.option("--tags", "-T", help="New tags (comma-separated)")
@click.option("--code", "-c", is_flag=True, help="Update code (will prompt for multiline input)")
def edit(snippet_id: int, title: str, description: str, language: str, tags: str, code: bool):
    """Edit an existing snippet."""
    db = Database()
    try:
        snippet = db.get_snippet(snippet_id)
        if not snippet:
            console.print(f"[red]Snippet #{snippet_id} not found.[/red]")
            return

        tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()] if tags else None
        code_content = None

        if code:
            console.print("[yellow]Current code:[/yellow]")
            console.print(snippet.code)
            console.print("\n[yellow]Enter new code:[/yellow]")
            code_content = get_multiline_input()

        db.update_snippet(
            snippet_id,
            title=title,
            description=description,
            code=code_content,
            language=language,
            tags=tag_list
        )

        console.print(f"[green]Snippet #{snippet_id} updated successfully![/green]")
    finally:
        db.close()


@cli.command()
@click.argument("snippet_id", type=int)
@click.confirmation_option(prompt="Are you sure you want to delete this snippet?")
def delete(snippet_id: int):
    """Delete a snippet."""
    db = Database()
    try:
        snippet = db.get_snippet(snippet_id)
        if not snippet:
            console.print(f"[red]Snippet #{snippet_id} not found.[/red]")
            return

        db.delete_snippet(snippet_id)
        console.print(f"[green]Snippet #{snippet_id} deleted successfully![/green]")
    finally:
        db.close()


@cli.command()
def tags():
    """List all available tags."""
    db = Database()
    try:
        all_tags = db.get_all_tags()
        if not all_tags:
            console.print("[yellow]No tags found.[/yellow]")
            return

        console.print("\n[bold]Available Tags:[/bold]")
        for tag in all_tags:
            console.print(f"  [green]{tag}[/green]")
        console.print(f"\n[dim]Total: {len(all_tags)} tag(s)[/dim]")
    finally:
        db.close()


@cli.command()
@click.argument("snippet_id", type=int)
@click.option("--copy", "-c", is_flag=True, help="Copy result to clipboard")
@click.option("--execute", "-e", is_flag=True, help="Execute the command after substitution (use with caution!)")
def exec(snippet_id: int, copy: bool, execute: bool):
    """Execute a snippet with variable substitution.

    This command will prompt for any variables found in the snippet
    (using {{variable}} or <variable> syntax) and show the result.
    """
    db = Database()
    try:
        snippet = db.get_snippet(snippet_id)
        if not snippet:
            console.print(f"[red]Snippet #{snippet_id} not found.[/red]")
            return

        # Parse variables from the snippet code
        variables = parse_variables(snippet.code)

        if variables:
            # Prompt user for variable values
            values = prompt_for_variables(variables)
            # Substitute variables in the code
            result_code = substitute_variables(snippet.code, values)
        else:
            console.print("[yellow]No variables found in snippet.[/yellow]")
            result_code = snippet.code

        # Display the result
        console.print("\n[bold green]Result:[/bold green]")
        from rich.syntax import Syntax
        syntax = Syntax(result_code, snippet.language, theme="monokai", line_numbers=False)
        from rich.panel import Panel
        console.print(Panel(syntax, border_style="green"))

        if copy:
            pyperclip.copy(result_code)
            console.print("\n[green]Result copied to clipboard![/green]")

        if execute:
            console.print("\n[bold yellow]Executing command...[/bold yellow]")
            import subprocess
            try:
                result = subprocess.run(result_code, shell=True, capture_output=True, text=True)
                if result.stdout:
                    console.print("\n[bold]Output:[/bold]")
                    console.print(result.stdout)
                if result.stderr:
                    console.print("\n[bold red]Error:[/bold red]")
                    console.print(result.stderr)
                console.print(f"\n[dim]Exit code: {result.returncode}[/dim]")
            except Exception as e:
                console.print(f"[red]Execution failed: {e}[/red]")
    finally:
        db.close()


if __name__ == "__main__":
    cli()
