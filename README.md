# Code Snippet Manager

A powerful CLI tool for managing, organizing, and searching your code snippets with syntax highlighting, tagging, and full-text search.

## Features

- **Add snippets** with title, description, language, and tags
- **Variable substitution** - use `{{variable}}` or `<variable>` placeholders for dynamic snippets
- **Full-text search** across all snippet content using SQLite FTS5
- **Tag-based organization** for easy categorization
- **Syntax highlighting** with Pygments for 500+ languages
- **Beautiful terminal output** using Rich formatting
- **Copy to clipboard** for quick snippet reuse
- **Filter by language or tags** to find snippets quickly
- **Local SQLite database** - all your snippets stay on your machine

## Installation

1. Navigate to the project directory:
```bash
cd snippet-manager
```

2. Install in development mode:
```bash
pip install -e .
```

Or install dependencies manually:
```bash
pip install -r requirements.txt
```

## Usage

After installation, use the `snip` command:

### Add a snippet

Interactive mode (recommended for multiline code):
```bash
snip add
```

One-liner with inline code:
```bash
snip add -t "Quick sort" -l python -T "algorithm,sorting" -c "def quicksort(arr): ..."
```

### List snippets

List all snippets:
```bash
snip list
```

Filter by language:
```bash
snip list --language python
```

Filter by tags (shows snippets with ALL specified tags):
```bash
snip list --tags "algorithm,sorting"
```

Limit results:
```bash
snip list --limit 10
```

### View a snippet

View with syntax highlighting:
```bash
snip view 1
```

View and copy to clipboard:
```bash
snip view 1 --copy
```

View with variable substitution:
```bash
snip view 1 --sub
```

### Execute a snippet with variable substitution

Use the `exec` command to substitute variables in snippets (similar to pet):
```bash
snip exec 1
```

Execute and copy result to clipboard:
```bash
snip exec 1 --copy
```

Execute the command after substitution:
```bash
snip exec 1 --execute
```

### Search snippets

Full-text search across title, description, and code:
```bash
snip search "binary tree"
```

Search supports AND, OR, and phrase queries:
```bash
snip search "algorithm AND sorting"
snip search '"quick sort"'
```

### Edit a snippet

Update title:
```bash
snip edit 1 --title "New Title"
```

Update tags:
```bash
snip edit 1 --tags "new,tags"
```

Update code (will prompt for multiline input):
```bash
snip edit 1 --code
```

### Delete a snippet

```bash
snip delete 1
```

### List all tags

```bash
snip tags
```

## Examples

**Add a Python function:**
```bash
snip add -t "Fibonacci generator" -l python -T "algorithm,math"
# Then paste your code and press Ctrl+D (Linux/Mac) or Ctrl+Z (Windows)
```

**Add a snippet with variables:**
```bash
snip add -t "Git commit" -l bash -T "git,workflow" -c "git commit -m '{{message}}'"
# or using <> syntax:
snip add -t "Docker run" -l bash -T "docker" -c "docker run -d --name <container_name> <image_name>"
```

**Use a snippet with variables:**
```bash
snip exec 1
# You'll be prompted to fill in values for {{message}}, <container_name>, etc.
```

**Find all JavaScript snippets:**
```bash
snip list --language javascript
```

**Search for snippets about "authentication":**
```bash
snip search authentication
```

**View snippet #5 with variable substitution and copy:**
```bash
snip view 5 --sub --copy
```

## Database Location

Snippets are stored in: `~/.snippet-manager/snippets.db`

To backup your snippets, simply copy this file.

## Supported Languages

Syntax highlighting works with 500+ languages via Pygments, including:
- Python, JavaScript, TypeScript, Java, C, C++, C#
- Go, Rust, Ruby, PHP, Swift, Kotlin
- HTML, CSS, SQL, Shell, Bash
- And many more!

## Variable Substitution

Snippet-manager supports dynamic variables in your snippets, similar to [pet](https://github.com/knqyf263/pet). You can use placeholders that will be replaced with values you provide at runtime.

### Variable Syntax

Two syntaxes are supported:
- `{{variable_name}}` - Double curly braces
- `<variable_name>` - Angle brackets

### Examples

**Git workflow snippets:**
```bash
# Add a snippet
snip add -t "Git commit with scope" -l bash -T "git" \
  -c "git commit -m '{{scope}}: {{message}}'"

# Use it
snip exec 1
# Prompts:
#   scope: feat
#   message: add user authentication
# Result: git commit -m 'feat: add user authentication'
```

**Docker commands:**
```bash
snip add -t "Run container" -l bash -T "docker" \
  -c "docker run -d -p <host_port>:<container_port> --name <name> <image>"

snip exec 2 --copy  # Fill in values and copy to clipboard
```

**API requests:**
```bash
snip add -t "cURL POST request" -l bash -T "api,http" \
  -c "curl -X POST {{url}} -H 'Content-Type: application/json' -d '{{data}}'"
```

## Tips

- Use descriptive tags to organize snippets by category (e.g., "algorithm", "web", "database")
- Add variables to snippets for reusable templates with `{{var}}` or `<var>` syntax
- Use `snip exec` for quick variable substitution, or `snip view --sub` to preview
- The search feature is very powerful - use it to find snippets by any keyword
- Press Ctrl+D (Unix) or Ctrl+Z (Windows) to finish multiline input
- Combine filters: `snip list --language python --tags algorithm`

## Development

Run the CLI during development:
```bash
python -m snippets.cli
```

## License

MIT License
