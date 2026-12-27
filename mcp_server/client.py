import asyncio
import json
import sys

from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def fetch_student_data(student_id, section_id):

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[
            "-m",
            "mcp_server.server",
            section_id
        ],
        cwd=str(Path(__file__).resolve().parents[1])
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            async def call_tool(tool_name):

                result = await session.call_tool(
                    tool_name,
                    arguments={"student_id": student_id}
                )

                if result.isError:
                    return {"error": "MCP tool execution failed"}

                return json.loads(result.content[0].text)

            student = await call_tool("get_student")

            if "error" in student:
                return student

            performance = await call_tool("get_performance")

            if "error" in performance:
                return performance

            statistics = await call_tool("calculate_statistics")

            if "error" in statistics:
                return statistics

            return {
                "student": student,
                "performance": performance["performance"],
                "statistics": statistics
            }


async def test_access():

    result_a = await fetch_student_data(1001, "A")

    assert "student" in result_a, result_a

    print("Section A: Access granted")

    result_b = await fetch_student_data(1001, "B")

    assert "error" in result_b, result_b

    print("Section B: Access denied")

    result_c = await fetch_student_data(1001, "C")

    assert "error" in result_c, result_c

    print("Section C: Access denied")

    print("MCP section access test passed")


if __name__ == "__main__":
    asyncio.run(test_access())