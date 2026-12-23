"""高德地图MCP服务封装"""

import json
from typing import List, Dict, Any, Optional
import requests
from hello_agents.tools import MCPTool
from ..config import get_settings
from ..models.schemas import Location, POIInfo, WeatherInfo

# 全局MCP工具实例
_amap_mcp_tool = None


def get_amap_mcp_tool() -> MCPTool:
    """
    获取高德地图MCP工具实例(单例模式)
    
    Returns:
        MCPTool实例
    """
    global _amap_mcp_tool
    
    if _amap_mcp_tool is None:
        settings = get_settings()
        
        if not settings.amap_api_key:
            raise ValueError("高德地图API Key未配置,请在.env文件中设置AMAP_API_KEY")
        
        # 创建MCP工具
        _amap_mcp_tool = MCPTool(
            name="amap",
            description="高德地图服务,支持POI搜索、路线规划、天气查询等功能",
            # 强制 pin pydantic==2.13.4 避免 fastmcp 2.14.7 与 pydantic 2.14+ 的 eval_type_backport 不兼容
            server_command=["uvx", "--from", "amap-mcp-server", "--with", "pydantic==2.13.4", "amap-mcp-server"],
            env={"AMAP_MAPS_API_KEY": settings.amap_api_key},
            auto_expand=True  # 自动展开为独立工具
        )
        
        print(f"✅ 高德地图MCP工具初始化成功")
        print(f"   工具数量: {len(_amap_mcp_tool._available_tools)}")
        
        # 打印可用工具列表
        if _amap_mcp_tool._available_tools:
            print("   可用工具:")
            for tool in _amap_mcp_tool._available_tools[:5]:  # 只打印前5个
                print(f"     - {tool.get('name', 'unknown')}")
            if len(_amap_mcp_tool._available_tools) > 5:
                print(f"     ... 还有 {len(_amap_mcp_tool._available_tools) - 5} 个工具")
    
    return _amap_mcp_tool


def _as_text(value: Any) -> str:
    """把高德返回的字段安全转成字符串(缺失时高德会用空列表 [] 表示)"""
    if isinstance(value, str):
        return value
    if value is None or isinstance(value, (list, tuple, dict)):
        return ""
    return str(value)


def _extract_json_block(text: str) -> str:
    """从夹杂说明文字的文本中截取第一段完整 JSON(使用括号配对,支持嵌套)"""
    # 优先取 ```json ... ``` 代码块
    if "```" in text:
        for part in text.split("```"):
            block = part.strip()
            if block.lower().startswith("json"):
                block = block[4:].strip()
            if block.startswith("{") or block.startswith("["):
                return block

    starts = [i for i in (text.find("{"), text.find("[")) if i != -1]
    if not starts:
        return ""
    start = min(starts)

    opening = text[start]
    closing = "}" if opening == "{" else "]"
    depth = 0
    in_string = False
    escape = False
    for i in range(start, len(text)):
        char = text[i]
        if in_string:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == '"':
                in_string = False
            continue
        if char == '"':
            in_string = True
        elif char == opening:
            depth += 1
        elif char == closing:
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
    return ""


def _parse_mcp_payload(result: Any) -> Optional[Dict[str, Any]]:
    """
    解析MCP工具返回的文本为JSON对象

    MCPTool.run 的返回形如:
        "工具 'maps_weather' 执行结果:\n{\n  \"city\": \"北京市\", ... }"
    也兼容直接返回JSON、带代码块或前后夹杂说明文字的情况。
    """
    if isinstance(result, dict):
        return result
    if not isinstance(result, str) or not result.strip():
        return None

    text = result.strip()

    # 去掉 "工具 'xxx' 执行结果:" 前缀
    if text.startswith("工具"):
        _, sep, rest = text.partition("\n")
        if sep:
            text = rest.strip()

    for candidate in (text, _extract_json_block(text)):
        if not candidate:
            continue
        try:
            data = json.loads(candidate)
        except (json.JSONDecodeError, TypeError):
            continue
        if isinstance(data, dict):
            return data
    return None


def _parse_location(raw: Any) -> Optional[Location]:
    """把高德的 "经度,纬度" 字符串解析为Location"""
    if isinstance(raw, dict):
        longitude, latitude = raw.get("longitude"), raw.get("latitude")
        try:
            return Location(longitude=float(longitude), latitude=float(latitude))
        except (TypeError, ValueError):
            return None

    if not isinstance(raw, str) or "," not in raw:
        return None

    longitude, _, latitude = raw.partition(",")
    try:
        return Location(longitude=float(longitude), latitude=float(latitude))
    except ValueError:
        return None


def _format_route_description(distance: float, duration: int, highlights: List[str]) -> str:
    """生成路线文字描述"""
    distance_text = f"{distance / 1000:.1f} 公里" if distance >= 1000 else f"{int(distance)} 米"

    minutes = int(duration // 60)
    if minutes >= 60:
        duration_text = f"{minutes // 60} 小时 {minutes % 60} 分钟"
    else:
        duration_text = f"{minutes} 分钟"

    description = f"全程约 {distance_text},预计 {duration_text}"
    if highlights:
        description += ";主要途经:" + " → ".join(highlights[:5])
    return description


class AmapService:
    """高德地图服务封装类"""
    
    def __init__(self):
        """初始化服务"""
        self.mcp_tool = get_amap_mcp_tool()

    def _call_mcp(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        调用MCP工具并把返回文本解析为JSON对象

        Raises:
            ValueError: 返回内容无法解析
            RuntimeError: 高德接口返回错误信息
        """
        result = self.mcp_tool.run({
            "action": "call_tool",
            "tool_name": tool_name,
            "arguments": arguments
        })

        data = _parse_mcp_payload(result)
        if data is None:
            raise ValueError(f"高德MCP工具 {tool_name} 返回内容无法解析")

        if data.get("error"):
            raise RuntimeError(str(data["error"]))

        return data

    def _rest_get(self, path: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """直接调用高德Web服务(用于MCP工具数据不完整或不可用的场景)"""
        settings = get_settings()
        response = requests.get(
            f"https://restapi.amap.com{path}",
            params={"key": settings.amap_api_key, **params},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        if str(data.get("status")) != "1":
            raise RuntimeError(data.get("info") or f"高德接口调用失败: {data.get('infocode')}")

        return data
    
    def search_poi(self, keywords: str, city: str, citylimit: bool = True) -> List[POIInfo]:
        """
        搜索POI
        
        Args:
            keywords: 搜索关键词
            city: 城市
            citylimit: 是否限制在城市范围内
            
        Returns:
            POI信息列表
        """
        try:
            # MCP的maps_text_search不返回坐标/电话,这里直接调用Web服务获取完整POI信息
            data = self._rest_get("/v3/place/text", {
                "keywords": keywords,
                "city": city,
                "citylimit": "true" if citylimit else "false",
                "offset": 20,
                "extensions": "all"
            })

            pois: List[POIInfo] = []
            for item in data.get("pois") or []:
                if not isinstance(item, dict):
                    continue
                pois.append(POIInfo(
                    id=_as_text(item.get("id")),
                    name=_as_text(item.get("name")),
                    type=_as_text(item.get("type")),
                    address=_as_text(item.get("address")),
                    location=_parse_location(item.get("location")),
                    tel=_as_text(item.get("tel")) or None
                ))

            print(f"✅ POI搜索成功: {keywords}@{city}, 共 {len(pois)} 条")
            return pois

        except Exception as e:
            print(f"❌ POI搜索失败: {str(e)}")
            return []
    
    def get_weather(self, city: str) -> List[WeatherInfo]:
        """
        查询天气
        
        Args:
            city: 城市名称
            
        Returns:
            天气信息列表
        """
        try:
            data = self._call_mcp("maps_weather", {"city": city})

            weather_list: List[WeatherInfo] = []
            for item in data.get("forecasts") or []:
                if not isinstance(item, dict):
                    continue
                weather_list.append(WeatherInfo(
                    date=_as_text(item.get("date")),
                    day_weather=_as_text(item.get("dayweather") or item.get("day_weather")),
                    night_weather=_as_text(item.get("nightweather") or item.get("night_weather")),
                    day_temp=item.get("daytemp", item.get("day_temp")) or 0,
                    night_temp=item.get("nighttemp", item.get("night_temp")) or 0,
                    wind_direction=_as_text(item.get("daywind") or item.get("nightwind")),
                    wind_power=_as_text(item.get("daypower") or item.get("nightpower"))
                ))

            print(f"✅ 天气查询成功: {city}, 共 {len(weather_list)} 天预报")
            return weather_list

        except Exception as e:
            print(f"❌ 天气查询失败: {str(e)}")
            return []
    
    def plan_route(
        self,
        origin_address: str,
        destination_address: str,
        origin_city: Optional[str] = None,
        destination_city: Optional[str] = None,
        route_type: str = "walking"
    ) -> Dict[str, Any]:
        """
        规划路线
        
        Args:
            origin_address: 起点地址
            destination_address: 终点地址
            origin_city: 起点城市
            destination_city: 终点城市
            route_type: 路线类型 (walking/driving/transit)
            
        Returns:
            路线信息
        """
        try:
            # 公共交通的MCP工具会向stdout打印调试数据污染MCP协议,这里直接走Web服务
            if route_type == "transit":
                if not (origin_city and destination_city):
                    raise ValueError("公共交通路线规划需要同时提供起点城市和终点城市")
                return self._plan_transit_route(
                    origin_address,
                    destination_address,
                    origin_city,
                    destination_city
                )

            # 根据路线类型选择工具
            tool_map = {
                "walking": "maps_direction_walking_by_address",
                "driving": "maps_direction_driving_by_address"
            }
            
            tool_name = tool_map.get(route_type, "maps_direction_walking_by_address")
            
            # 构建参数
            arguments: Dict[str, Any] = {
                "origin_address": origin_address,
                "destination_address": destination_address
            }

            if origin_city:
                arguments["origin_city"] = origin_city
            if destination_city:
                arguments["destination_city"] = destination_city

            data = self._call_mcp(tool_name, arguments)
            return self._build_route(data, route_type)

        except Exception as e:
            print(f"❌ 路线规划失败: {str(e)}")
            return {}

    def _plan_transit_route(
        self,
        origin_address: str,
        destination_address: str,
        origin_city: str,
        destination_city: str
    ) -> Dict[str, Any]:
        """公共交通路线规划(直接调用高德Web服务)"""
        origin = self._rest_get("/v3/geocode/geo", {"address": origin_address, "city": origin_city})
        destination = self._rest_get("/v3/geocode/geo", {"address": destination_address, "city": destination_city})

        origin_points = origin.get("geocodes") or []
        destination_points = destination.get("geocodes") or []
        if not origin_points or not destination_points:
            return {}

        data = self._rest_get("/v3/direction/transit/integrated", {
            "origin": origin_points[0].get("location"),
            "destination": destination_points[0].get("location"),
            "city": origin_city,
            "cityd": destination_city
        })
        return self._build_transit_route(data)

    def _build_route(self, data: Dict[str, Any], route_type: str) -> Dict[str, Any]:
        """解析步行/驾车路线结果"""
        route = data.get("route") or {}
        paths = route.get("paths") or []
        if not paths:
            return {}

        path = paths[0]
        distance = float(path.get("distance") or 0)
        duration = int(float(path.get("duration") or 0))

        highlights = [
            step.get("instruction")
            for step in path.get("steps") or []
            if isinstance(step, dict) and step.get("instruction")
        ]

        print(f"✅ 路线规划成功: {route_type}, {distance} 米 / {duration} 秒")
        return {
            "distance": distance,
            "duration": duration,
            "route_type": route_type,
            "description": _format_route_description(distance, duration, highlights)
        }

    def _build_transit_route(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """解析公共交通路线结果"""
        route = data.get("route") or {}
        transits = route.get("transits") or []
        if not transits:
            return {}

        transit = transits[0]
        distance = float(route.get("distance") or transit.get("walking_distance") or 0)
        duration = int(float(transit.get("duration") or 0))

        highlights: List[str] = []
        for segment in transit.get("segments") or []:
            if not isinstance(segment, dict):
                continue
            for line in (segment.get("bus") or {}).get("buslines") or []:
                if isinstance(line, dict) and line.get("name"):
                    highlights.append(line["name"])
            railway_name = (segment.get("railway") or {}).get("name")
            if railway_name:
                highlights.append(railway_name)

        print(f"✅ 公共交通路线规划成功: {distance} 米 / {duration} 秒")
        return {
            "distance": distance,
            "duration": duration,
            "route_type": "transit",
            "description": _format_route_description(distance, duration, highlights)
        }
    
    def geocode(self, address: str, city: Optional[str] = None) -> Optional[Location]:
        """
        地理编码(地址转坐标)

        Args:
            address: 地址
            city: 城市

        Returns:
            经纬度坐标
        """
        try:
            arguments = {"address": address}
            if city:
                arguments["city"] = city

            data = self._call_mcp("maps_geo", arguments)

            for item in data.get("return") or []:
                if not isinstance(item, dict):
                    continue
                location = _parse_location(item.get("location"))
                if location:
                    print(f"✅ 地理编码成功: {address} -> {location.longitude},{location.latitude}")
                    return location

            print(f"⚠️  地理编码无结果: {address}")
            return None

        except Exception as e:
            print(f"❌ 地理编码失败: {str(e)}")
            return None

    def get_poi_detail(self, poi_id: str) -> Dict[str, Any]:
        """
        获取POI详情

        Args:
            poi_id: POI ID

        Returns:
            POI详情信息
        """
        try:
            data = self._call_mcp("maps_search_detail", {"id": poi_id})

            # 坐标统一成 {"longitude": .., "latitude": ..} 便于前端使用
            location = _parse_location(data.get("location"))
            if location:
                data["location"] = location.model_dump()

            return data

        except Exception as e:
            print(f"❌ 获取POI详情失败: {str(e)}")
            return {}


# 创建全局服务实例
_amap_service = None


def get_amap_service() -> AmapService:
    """获取高德地图服务实例(单例模式)"""
    global _amap_service
    
    if _amap_service is None:
        _amap_service = AmapService()
    
    return _amap_service
