"""Utility functions for snippet manager."""

import re
from typing import Optional, List, Dict
from rich.console import Console
from rich.syntax import Syntax
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt
from pygments.lexers import get_lexer_by_name, guess_lexer
from pygments.util import ClassNotFound
from snippets.models import Snippet

console = Console()


def get_language_lexer(language: str, code: str) -> str:
    """Get the appropriate lexer for syntax highlighting."""
    try:
        get_lexer_by_name(language)
        return language
    except ClassNotFound:
        try:
            lexer = guess_lexer(code)
            return lexer.name.lower()
        except:
            return "text"


def display_snippet(snippet: Snippet, show_code: bool = True):
    """Display a snippet with formatting."""
    console.print(f"\n[bold cyan]#{snippet.id} - {snippet.title}[/bold cyan]")

    if snippet.description:
        console.print(f"[dim]{snippet.description}[/dim]")

    console.print(f"\n[yellow]Language:[/yellow] {snippet.language}")

    if snippet.tags:
        tags_str = ", ".join([f"[green]{tag}[/green]" for tag in snippet.tags])
        console.print(f"[yellow]Tags:[/yellow] {tags_str}")

    console.print(f"[dim]Created: {snippet.created_at[:10]} | Updated: {snippet.updated_at[:10]}[/dim]")

    if show_code:
        syntax = Syntax(snippet.code, get_language_lexer(snippet.language, snippet.code),
                       theme="monokai", line_numbers=True)
        console.print("\n")
        console.print(Panel(syntax, border_style="blue"))


def display_snippet_list(snippets: list[Snippet]):
    """Display a list of snippets in a table."""
    if not snippets:
        console.print("[yellow]No snippets found.[/yellow]")
        return

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("ID", style="cyan", width=6)
    table.add_column("Title", style="bold")
    table.add_column("Language", style="yellow", width=12)
    table.add_column("Tags", style="green")
    table.add_column("Updated", style="dim", width=12)

    for snippet in snippets:
        tags_str = ", ".join(snippet.tags) if snippet.tags else ""
        table.add_row(
            str(snippet.id),
            snippet.title[:50] + "..." if len(snippet.title) > 50 else snippet.title,
            snippet.language,
            tags_str[:30] + "..." if len(tags_str) > 30 else tags_str,
            snippet.updated_at[:10]
        )

    console.print(table)
    console.print(f"\n[dim]Total: {len(snippets)} snippet(s)[/dim]")


def get_multiline_input(prompt: str = "Enter code (Ctrl+D or Ctrl+Z when done):") -> str:
    """Get multiline input from user."""
    console.print(f"[yellow]{prompt}[/yellow]")
    lines = []
    try:
        while True:
            line = input()
            lines.append(line)
    except EOFError:
        pass
    return "\n".join(lines)


def parse_variables(code: str) -> List[str]:
    """Extract variable placeholders from code.

    Supports both {{variable}} and <variable> syntax.
    Returns unique variable names in order of appearance.
    """
    # Match both {{variable}} and <variable> patterns
    pattern = r'\{\{([^}]+)\}\}|<([^>]+)>'
    matches = re.findall(pattern, code)

    # Flatten the tuples and get unique variables while preserving order
    variables = []
    seen = set()
    for match in matches:
        var = match[0] if match[0] else match[1]
        var = var.strip()
        if var and var not in seen:
            variables.append(var)
            seen.add(var)

    return variables


def prompt_for_variables(variables: List[str]) -> Dict[str, str]:
    """Prompt user to provide values for variables.

    Args:
        variables: List of variable names to prompt for

    Returns:
        Dictionary mapping variable names to user-provided values
    """
    values = {}

    if not variables:
        return values

    console.print("\n[bold cyan]Fill in the variables:[/bold cyan]")

    for var in variables:
        value = Prompt.ask(f"[yellow]{var}[/yellow]")
        values[var] = value

    return values


def substitute_variables(code: str, values: Dict[str, str]) -> str:
    """Replace variable placeholders with actual values.

    Supports both {{variable}} and <variable> syntax.

    Args:
        code: Code containing variable placeholders
        values: Dictionary mapping variable names to values

    Returns:
        Code with variables substituted
    """
    result = code

    for var, value in values.items():
        # Replace both {{var}} and <var> patterns
        result = re.sub(r'\{\{' + re.escape(var) + r'\}\}', value, result)
        result = re.sub(r'<' + re.escape(var) + r'>', value, result)

    return result
