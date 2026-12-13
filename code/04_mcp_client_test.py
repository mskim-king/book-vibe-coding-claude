"""04-4: 예제 MCP 서버(code/mcp_demo/notes_server.py)를 실제로 실행해 시험합니다.

MCP 공식 파이썬 SDK(패키지 `mcp`, 2.0.0 이상 필요)가 설치되어 있어야 합니다.
  python -m venv .venv && .venv/bin/pip install "mcp>=2"   (또는 uv add "mcp[cli]")
SDK 가 없으면 건너뜁니다(코드 검사에서 실패하지 않도록).
"""
import asyncio
import sys
import tempfile
from pathlib import Path

try:
    from mcp import Client
    from mcp.client.stdio import StdioServerParameters
except ImportError:
    print("mcp SDK 가 설치되어 있지 않아 건너뜁니다 (pip install 'mcp>=2')")
    sys.exit(0)

HERE = Path(__file__).resolve().parent / "mcp_demo"


async def main(root: Path) -> None:
    params = StdioServerParameters(
        command=sys.executable, args=[str(HERE / "notes_server.py")], env={"NOTES_ROOT": str(root)}
    )
    async with Client(params) as client:
        print("== 도구 목록 ==")
        for t in (await client.list_tools()).tools:
            print(f"- {t.name}: {(t.description or '').splitlines()[0]}")

        print("\n== list_files() ==")
        r = await client.call_tool("list_files", {})
        print(r.structured_content)

        print("\n== count_by_extension() ==")
        r = await client.call_tool("count_by_extension", {})
        print(r.structured_content)

        print("\n== 바깥 경로 시도: list_files('..') ==")
        r = await client.call_tool("list_files", {"subfolder": ".."})
        print("오류 여부:", r.is_error)
        print(r.content[0].text)

        print("\n== 자료와 프롬프트 ==")
        for res in (await client.list_resources()).resources:
            print("resource:", res.uri)
        for p in (await client.list_prompts()).prompts:
            print("prompt:", p.name)


with tempfile.TemporaryDirectory() as tmp:
    import subprocess
    subprocess.run([sys.executable, str(HERE / "make_notes.py"), tmp], check=True)
    asyncio.run(main(Path(tmp)))
