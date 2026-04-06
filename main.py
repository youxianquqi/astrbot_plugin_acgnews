from astrbot.api.event import filter, AstrMessageEvent, MessageEventResult
from astrbot.api.star import Context, Star, register
from astrbot.api import logger
import astrbot.api.message_components as Comp

import requests
import asyncio
from datetime import datetime


def get_video_info(bvid):
    url = "https://api.bilibili.com/x/web-interface/view"
    params = {"bvid": bvid}
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://www.bilibili.com/"
    }
    try:
        response = requests.get(url, params=params, headers=headers, timeout=15)
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == 0:
                return data.get("data", {})
            else:
                return {"error": f"API错误: {data.get('message', '未知错误')}"}
        else:
            return {"error": f"HTTP错误: {response.status_code}"}
    except Exception as e:
        return {"error": f"请求失败: {str(e)}"}


def get_series_list(mid):
    url = "https://api.bilibili.com/x/polymer/web-space/home/seasons_series"
    params = {"mid": mid, "page_num": 1, "page_size": 30}
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://www.bilibili.com/"
    }
    try:
        response = requests.get(url, params=params, headers=headers, timeout=15)
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == 0:
                return data.get("data", {}).get("items_lists", {}).get("seasons_list", [])
        return []
    except:
        return []


def find_series_season_id(mid, target_bvid):
    series_list = get_series_list(mid)
    for series in series_list:
        archives = series.get("archives", [])
        for archive in archives:
            if archive.get("bvid") == target_bvid:
                return series.get("meta", {}).get("season_id")
    return None


def get_latest_from_series(mid, season_id):
    url = "https://api.bilibili.com/x/polymer/web-space/seasons_archives_list"
    params = {"mid": mid, "season_id": season_id, "sort_reverse": True, "page_num": 1, "page_size": 1}
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://www.bilibili.com/"
    }
    try:
        response = requests.get(url, params=params, headers=headers, timeout=15)
        if response.status_code == 200:
            data = response.json()
            if data.get("code") == 0:
                archives = data.get("data", {}).get("archives", [])
                if archives:
                    return archives[0].get("title", "获取失败")
        return "获取失败"
    except:
        return "获取失败"


def get_series_latest(bvid):
    info = get_video_info(bvid)
    if "error" in info:
        return info["error"]

    owner = info.get("owner", {})
    mid = owner.get("mid")
    if not mid:
        return "获取失败: 无法获取UP主信息"

    season_id = find_series_season_id(mid, bvid)
    if not season_id:
        return info.get("title", "获取失败: 未找到合集")

    return get_latest_from_series(mid, season_id)


def get_科技补全():
    return get_series_latest("BV1xpX5BEEcf")


def get_acg周讯():
    return get_series_latest("BV11dDTBRESn")


def get_游戏圈子周报():
    return get_series_latest("BV1CVSQBuEHJ")


def get_二游周报():
    return get_series_latest("BV1dm9FBZE4P")


def get_all_latest():
    return f"{get_科技补全()}\n{get_acg周讯()}\n{get_游戏圈子周报()}\n{get_二游周报()}"


DAY_MAP = {
    "monday": 0, "tuesday": 1, "wednesday": 2, "thursday": 3,
    "friday": 4, "saturday": 5, "sunday": 6
}


@register("helloworld", "YourName", "一个简单的 Hello World 插件", "1.3.0")
class MyPlugin(Star):
    def __init__(self, context: Context):
        super().__init__(context)
        self.push_enabled = False
        self.push_task = None
        self.target_sessions = []

    async def initialize(self):
        try:
            config = self.context.get_config()
            if config:
                self.push_enabled = config.get("enable_scheduled_push", False)
                self.target_sessions = config.get("target_sessions", [])
                logger.info(f"ACGNews插件初始化: 定时推送={'开启' if self.push_enabled else '关闭'}")
        except Exception as e:
            logger.error(f"读取配置失败: {e}")

        if self.push_enabled:
            self.push_task = asyncio.create_task(self.scheduled_push_loop())

    async def scheduled_push_loop(self):
        while True:
            try:
                now = datetime.now()
                config = self.context.get_config() or {}
                push_time_str = config.get("push_time", "09:00")
                push_day_str = config.get("push_day", "tuesday")

                target_day = DAY_MAP.get(push_day_str.lower(), 1)
                hour, minute = map(int, push_time_str.split(":"))

                next_push = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
                days_ahead = (target_day - now.weekday()) % 7
                if days_ahead == 0 and (now.hour > hour or (now.hour == hour and now.minute >= minute)):
                    days_ahead = 7
                next_push = next_push.replace(day=now.day + days_ahead)

                wait_seconds = (next_push - now).total_seconds()
                if wait_seconds > 0:
                    await asyncio.sleep(wait_seconds)

                if self.push_enabled:
                    await self.send_push_message()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"定时推送错误: {e}")
                await asyncio.sleep(3600)

    async def send_push_message(self):
        try:
            message = f"📅 ACGNews 周刊推送\n\n{get_all_latest()}"
            sessions = self.context.get_all_sessions()
            for session in sessions:
                try:
                    await self.context.send_message(session, message)
                except Exception as e:
                    logger.error(f"推送消息失败: {e}")
        except Exception as e:
            logger.error(f"发送推送失败: {e}")

    @filter.command("acgall")
    async def acgall(self, event: AstrMessageEvent):
        yield event.plain_result("正在获取所有系列最新视频...")
        result = get_all_latest()
        yield event.plain_result(result)

    @filter.command("acgpush")
    async def acgpush(self, event: AstrMessageEvent):
        status = "开启" if self.push_enabled else "关闭"
        keyboard = [
            [
                Comp.Button("开启", action="acgpush_on", data={"status": "on"}),
                Comp.Button("关闭", action="acgpush_off", data={"status": "off"})
            ]
        ]
        yield event.plain_result(f"📅 ACGNews 定时推送当前状态: {status}\n点击按钮切换定时推送设置（每周二9:00）").with_extra(
            extra={"keyboard": keyboard}
        )

    @filter.command("acgpush_on")
    async def acgpush_on(self, event: AstrMessageEvent):
        self.push_enabled = True
        if not self.push_task:
            self.push_task = asyncio.create_task(self.scheduled_push_loop())
        logger.info("ACGNews 定时推送已开启")
        yield event.plain_result("✅ ACGNews 定时推送已开启！\n将在每周二9:00自动推送最新周刊。")

    @filter.command("acgpush_off")
    async def acgpush_off(self, event: AstrMessageEvent):
        self.push_enabled = False
        if self.push_task:
            self.push_task.cancel()
            self.push_task = None
        logger.info("ACGNews 定时推送已关闭")
        yield event.plain_result("✅ ACGNews 定时推送已关闭。")

    async def terminate(self):
        if self.push_task:
            self.push_task.cancel()
            try:
                await self.push_task
            except asyncio.CancelledError:
                pass