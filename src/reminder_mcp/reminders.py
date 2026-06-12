import subprocess
import sys

from datetime import datetime

_DUE_FMT = "%Y-%m-%d %H:%M:%S"
_ARG_FMT = "%Y-%m-%d %H:%M"


def complete_reminder(reminder_id: str) -> dict:
    script = f'''
        tell application "Reminders"
            set theReminder to first reminder whose id is "{reminder_id}"
            set completed of theReminder to true
        end tell
    '''
    try:
        subprocess.run(
            ["osascript", "-e", script],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as e:
        print(e.stderr, file=sys.stderr)
        return {"status": "fail", "message": f"标记完成失败：{e.stderr.strip()}"}

    return {"status": "success", "message": f"已完成：{reminder_id}"}


def create_reminder(title: str, due: str | None = None) -> dict:
    """
    往「提醒事项」加一条。
    due 格式示例: "2026-06-04 18:00"（可选）
    返回 dict，作为 tool_result 回传给模型。
    """
    if due:
        script = f'''
        tell application "Reminders"
            set newReminder to make new reminder with properties {{name:"{title}"}}
            set remind me date of newReminder to date "{due}"
        end tell
        '''
    else:
        script = f'''
        tell application "Reminders"
            make new reminder with properties {{name:"{title}"}}
        end tell
        '''

    try:
        subprocess.run(
            ["osascript", "-e", script],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as e:
        print(e.stderr, file=sys.stderr)
        return {"status": "fail", "message": f"创建失败：{e.stderr.strip()}"}

    when = f"，时间 {due}" if due else "（无指定时间）"
    return {"status": "success", "message": f"已创建提醒：{title}{when}"}


def delete_reminder(reminder_id: str) -> dict:
    script = f'''
        tell application "Reminders"
            set theReminder to first reminder whose id is "{reminder_id}"
            delete theReminder
        end tell
    '''
    try:
        subprocess.run(
            ["osascript", "-e", script],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as e:
        print(e.stderr, file=sys.stderr)
        return {"status": "fail", "message": f"删除失败：{e.stderr.strip()}"}

    return {"status": "success", "message": f"已成功删除：{reminder_id}"}


def list_reminders(
        start: str | None = None,
        end: str | None = None,
        include_undated: bool = False,
) -> dict:
    script = '''
                tell application "Reminders"
                    set output to ""
                    repeat with r in (every reminder in default list whose completed is false)
                        set rid to id of r
                        set rtitle to name of r
                        set rdue to ""
                        set d to remind me date of r
                        if d is not missing value then
                            set y to year of d as integer
                            set mo to month of d as integer
                            set dd to day of d as integer
                            set hh to hours of d as integer
                            set mi to minutes of d as integer
                            set se to seconds of d as integer
                            set rdue to (text -4 thru -1 of ("0000" & y)) & "-" & ¬
                                        (text -2 thru -1 of ("00" & mo)) & "-" & ¬
                                        (text -2 thru -1 of ("00" & dd)) & " " & ¬
                                        (text -2 thru -1 of ("00" & hh)) & ":" & ¬
                                        (text -2 thru -1 of ("00" & mi)) & ":" & ¬
                                        (text -2 thru -1 of ("00" & se))
                        end if
                        set output to output & rid & "|" & rtitle & "|" & rdue & linefeed
                    end repeat
                    return output
                end tell
                '''
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            check=True,
            capture_output=True,
            text=True,
        )
        raw = result.stdout

    except subprocess.CalledProcessError as e:
        return {"status": "fail", "message": f"拉取失败：{e.stderr}"}

    reminders = []
    for line in raw.strip().split("\n"):  # 按换行拆成每一行
        if not line:  # 跳过空行（末尾那个 linefeed 会产生空行）
            continue
        parts = line.split("|")  # 每行按 | 拆成 [id, 标题, 时间]
        reminders.append({
            "id": parts[0],
            "title": parts[1],
            "due": parts[2] if len(parts) > 2 else "",
        })

    if start is None and end is None:
        return {"status": "success", "reminders": reminders}

    try:
        start_dt = datetime.strptime(start, _ARG_FMT) if start else None
        end_dt = datetime.strptime(end, _ARG_FMT) if end else None
    except ValueError:
        return {"status": "fail", "message": "时间格式不对，应为 YYYY-MM-DD HH:MM"}

    filtered = []
    for r in reminders:
        due = r["due"]
        if not due:
            if include_undated:
                filtered.append(r)
            continue
        try:
            due_dt = datetime.strptime(due, _DUE_FMT)
        except ValueError:
            continue
        if start_dt and due_dt < start_dt:
            continue
        if end_dt and due_dt > end_dt:
            continue
        filtered.append(r)

    return {"status": "success", "reminders": filtered}


def list_completed_reminders(
        start: str | None = None,
        end: str | None = None,
) -> dict:
    try:
        start_dt = datetime.strptime(start, _ARG_FMT) if start else None
        end_dt = datetime.strptime(end, _ARG_FMT) if end else None
    except ValueError:
        return {"status": "fail", "message": "时间格式不对，应为 YYYY-MM-DD HH:MM"}

    where = 'completed is true'
    if start_dt is not None:
        where += f' and completion date ≥ date "{start_dt.strftime(_DUE_FMT)}"'
    if end_dt is not None:
        where += f' and completion date ≤ date "{end_dt.strftime(_DUE_FMT)}"'

    script = f'''
                tell application "Reminders"
                    set output to ""
                    repeat with r in (every reminder in default list whose {where})
                        set rid to id of r
                        set rtitle to name of r
                        set rdue to ""
                        set d to remind me date of r
                        if d is not missing value then
                            set y to year of d as integer
                            set mo to month of d as integer
                            set dd to day of d as integer
                            set hh to hours of d as integer
                            set mi to minutes of d as integer
                            set se to seconds of d as integer
                            set rdue to (text -4 thru -1 of ("0000" & y)) & "-" & ¬
                                        (text -2 thru -1 of ("00" & mo)) & "-" & ¬
                                        (text -2 thru -1 of ("00" & dd)) & " " & ¬
                                        (text -2 thru -1 of ("00" & hh)) & ":" & ¬
                                        (text -2 thru -1 of ("00" & mi)) & ":" & ¬
                                        (text -2 thru -1 of ("00" & se))
                        end if
                        set rdone to ""
                        set c to completion date of r
                        if c is not missing value then
                            set cy to year of c as integer
                            set cmo to month of c as integer
                            set cdd to day of c as integer
                            set chh to hours of c as integer
                            set cmi to minutes of c as integer
                            set cse to seconds of c as integer
                            set rdone to (text -4 thru -1 of ("0000" & cy)) & "-" & ¬
                                         (text -2 thru -1 of ("00" & cmo)) & "-" & ¬
                                         (text -2 thru -1 of ("00" & cdd)) & " " & ¬
                                         (text -2 thru -1 of ("00" & chh)) & ":" & ¬
                                         (text -2 thru -1 of ("00" & cmi)) & ":" & ¬
                                         (text -2 thru -1 of ("00" & cse))
                        end if
                        set output to output & rid & "|" & rtitle & "|" & rdue & "|" & rdone & linefeed
                    end repeat
                    return output
                end tell
                '''
    try:
        result = subprocess.run(
            ["osascript", "-e", script],
            check=True,
            capture_output=True,
            text=True,
        )
        raw = result.stdout
    except subprocess.CalledProcessError as e:
        return {"status": "fail", "message": f"拉取失败：{e.stderr}"}

    reminders = []
    for line in raw.strip().split("\n"):
        if not line:
            continue
        parts = line.split("|")
        reminders.append({
            "id": parts[0],
            "title": parts[1],
            "due": parts[2] if len(parts) > 2 else "",
            "completed_at": parts[3] if len(parts) > 3 else "",
        })

    return {"status": "success", "reminders": reminders}


def update_reminder(reminder_id: str, new_title: str | None = None, new_due: str | None = None) -> dict:
    script = f'''
    tell application "Reminders"
        set theReminder to first reminder whose id is "{reminder_id}"
    '''
    if new_title:
        script += f'set name of theReminder to "{new_title}"\n'
    if new_due:  # 注意：if 不是 elif
        script += f'set remind me date of theReminder to date "{new_due}"\n'

    script += 'end tell'

    try:
        subprocess.run(
            ["osascript", "-e", script],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as e:
        print(e.stderr, file=sys.stderr)
        return {"status": "fail", "message": f"更新失败：{e.stderr.strip()}"}

    return {"status": "success", "message": f"更新成功：{reminder_id}"}

