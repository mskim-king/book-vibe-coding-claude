"""04-4 의 예제 MCP 서버: 메모 폴더를 '읽기 전용'으로 보여 주는 작은 서버.

- 도구(tool) 2개: list_files, count_by_extension
- 자료(resource) 1개: notes://about
- 프롬프트(prompt) 1개: weekly_summary
안전을 위해 NOTES_ROOT 환경 변수로 정한 폴더 안쪽만 보고, 바깥 경로는 거부합니다.
stdio 서버는 표준 출력(stdout)에 아무것도 찍으면 안 되므로 로그는 stderr 로 보냅니다.
"""
import os
import sys
from collections import Counter
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

ROOT = Path(os.environ.get("NOTES_ROOT", ".")).resolve()
mcp = MCPServer("notes-helper")


def _inside(sub: str) -> Path:
    path = (ROOT / sub).resolve()
    if path != ROOT and ROOT not in path.parents:
        raise ToolError("허용된 폴더 바깥은 볼 수 없습니다")
    return path


@mcp.tool()
def list_files(subfolder: str = ".") -> list[str]:
    """메모 폴더 안의 파일 이름을 정렬해서 돌려줍니다(읽기 전용).

    Args:
        subfolder: 메모 폴더 기준 하위 폴더 (기본: 폴더 전체)
    """
    base = _inside(subfolder)
    print(f"list_files {subfolder}", file=sys.stderr)
    return sorted(str(p.relative_to(ROOT)) for p in base.rglob("*") if p.is_file())


@mcp.tool()
def count_by_extension() -> dict[str, int]:
    """메모 폴더의 파일을 확장자별로 센 결과를 돌려줍니다(읽기 전용)."""
    counts = Counter(p.suffix or "(확장자 없음)" for p in ROOT.rglob("*") if p.is_file())
    return dict(sorted(counts.items()))


@mcp.resource("notes://about")
def about() -> str:
    """이 서버가 하는 일을 설명하는 자료."""
    return "메모 폴더를 읽기 전용으로 보여 주는 예제 서버입니다."


@mcp.prompt()
def weekly_summary(topic: str) -> str:
    """주간 정리를 부탁하는 프롬프트 틀."""
    return f"메모 폴더의 파일 목록을 보고, '{topic}' 관련 파일을 묶어 한 문단으로 정리해 주세요."


if __name__ == "__main__":
    mcp.run(transport="stdio")
