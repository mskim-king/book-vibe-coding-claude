"""06-5 측정용: 도구가 많은 가짜 MCP 서버. 환경 변수 TOOL_COUNT(기본 30)만큼 도구를 만듭니다.

도구는 모두 의미 없는 읽기 전용 함수이며, '도구 정의가 컨텍스트를 얼마나 차지하는가'를 재기 위한 것입니다.
"""
import os

from mcp.server import MCPServer

mcp = MCPServer("many-tools")
N = int(os.environ.get("TOOL_COUNT", "30"))


def make(i: int):
    def tool(text: str) -> str:
        return text
    tool.__name__ = f"demo_tool_{i:02d}"
    return tool


for i in range(1, N + 1):
    mcp.tool(
        name=f"demo_tool_{i:02d}",
        description=(
            f"{i}번 예시 도구입니다. 입력한 문자열을 그대로 돌려줍니다. 실제로 하는 일은 없으며, "
            "도구 정의가 차지하는 분량을 재기 위한 용도입니다. 보고서, 일정, 파일, 메모와 관련 없는 요청에는 쓰지 않습니다."
        ),
    )(make(i))

if __name__ == "__main__":
    mcp.run(transport="stdio")
