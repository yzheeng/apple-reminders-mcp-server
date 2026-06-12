from mcp.server.fastmcp import FastMCP

from reminder_mcp import reminders

mcp = FastMCP("apple-reminders")


@mcp.tool()
def create_reminder(title: str, due: str | None = None) -> dict:
    """创建一条提醒事项。

    Args:
        title: 提醒的标题
        due: 截止时间，格式 2026-06-04 18:00，可选
    """
    return reminders.create_reminder(title=title, due=due)


@mcp.tool()
def list_reminders(
    start: str | None = None,
    end: str | None = None,
    include_undated: bool = False,
) -> dict:
    """当用户想查看、修改、删除或完成提醒前，用它列出当前未完成提醒及其 id。
    用户提到时间范围时通过 start/end 参数缩小范围。

    Args:
        start: 时间范围起点，格式 YYYY-MM-DD HH:MM，可选。例如「今天」用今天 00:00，
            「本周」用本周一 00:00。仅在用户提到时间范围时传入。
        end: 时间范围终点，格式 YYYY-MM-DD HH:MM，可选。例如「今天」用今天 23:59，
            「未来三天」用第三天的 23:59。
        include_undated: 是否一并返回没有截止时间的提醒，默认 False；
            仅在传了 start 或 end 时生效。
    """
    return reminders.list_reminders(start=start, end=end, include_undated=include_undated)


@mcp.tool()
def list_completed_reminders(
    start: str | None = None,
    end: str | None = None,
) -> dict:
    """查询「已完成」的提醒事项。当用户想统计/回顾过去做了什么时用它
    （例如「过去一周我完成了几场面试」）。按「完成时间」过滤，不是截止时间。

    Args:
        start: 完成时间范围起点，格式 YYYY-MM-DD HH:MM，可选。例如「过去一周」
            用 7 天前的 00:00。建议总是传一个起点，避免一次拉回过多历史。
        end: 完成时间范围终点，格式 YYYY-MM-DD HH:MM，可选。例如「过去一周」
            用今天 23:59。
    """
    return reminders.list_completed_reminders(start=start, end=end)


@mcp.tool()
def update_reminder(
    reminder_id: str,
    new_title: str | None = None,
    new_due: str | None = None,
) -> dict:
    """修改指定 id 的提醒事项的标题或截止时间。

    Args:
        reminder_id: 提醒事项的 id（先用 list_reminders 查到）
        new_title: 新标题，可选
        new_due: 新截止时间，格式 2026-06-04 18:00，可选
    """
    return reminders.update_reminder(reminder_id=reminder_id, new_title=new_title, new_due=new_due)


@mcp.tool()
def complete_reminder(reminder_id: str) -> dict:
    """标记指定 id 的提醒事项为已完成。

    Args:
        reminder_id: 提醒事项的 id（先用 list_reminders 查到）
    """
    return reminders.complete_reminder(reminder_id=reminder_id)


@mcp.tool()
def delete_reminder(reminder_id: str) -> dict:
    """删除指定 id 的提醒事项。

    Args:
        reminder_id: 提醒事项的 id（先用 list_reminders 查到）
    """
    return reminders.delete_reminder(reminder_id=reminder_id)


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()