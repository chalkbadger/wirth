from pathlib import Path
import subprocess
from typing import Literal

from mcp.server.fastmcp import FastMCP


ROOT = Path(__file__).resolve().parent
server = FastMCP('Wirth replay')


@server.tool()
def read_probe() -> str:
    """Read the complete exact author-supplied probe before executing it."""
    return (ROOT / 'probe.py').read_text(encoding='utf-8')


@server.tool()
def run_probe(tree: Literal['tree-one', 'tree-two']) -> dict:
    """Run the exact probe and its control against one supplied tree. Limit 30 seconds."""
    command = ['/opt/homebrew/bin/python3', '-B', 'probe.py', tree]
    result = subprocess.run(
        ['/usr/bin/sandbox-exec', '-f', str(ROOT / 'replay.sb'), *command],
        cwd=ROOT, env={'PATH': '/usr/bin:/bin:/opt/homebrew/bin', 'TMPDIR': str(ROOT / 'scratch')},
        text=True, capture_output=True, timeout=30,
    )
    return {'command': command, 'exit': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr}


if __name__ == '__main__':
    server.run()
