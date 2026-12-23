"""POI相关API路由"""

import requests
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from ...config import get_settings
from ...services.amap_service import get_amap_service
from ...services.unsplash_service import get_unsplash_service

router = APIRouter(prefix="/poi", tags=["POI"])

# 景点图片缓存: 景点名 -> 图片URL（避免重复请求,也避免第三方接口抖动）
_photo_cache: dict = {}


def _amap_photo_url(name: str) -> Optional[str]:
    """用高德 POI 检索接口取景点实景图（国内访问稳定,比 Unsplash 准）"""
    try:
        settings = get_settings()
        if not settings.amap_api_key:
            return None
        # 调用高德地图POI实景图API，返回JSON数据
        resp = requests.get(
            "https://restapi.amap.com/v3/place/text",
            params={
                "key": settings.amap_api_key,
                "keywords": name,
                "offset": 3,
                "page": 1,
                "extensions": "all",  # 必须带 all 才会返回 photos
            },
            timeout=8,
        )
        data = resp.json()
        for poi in data.get("pois", []) or []:
            photos = poi.get("photos") or []
            for photo in photos:
                url = photo.get("url")
                if url:
                    return url
    except Exception as e:
        print(f"⚠️  高德图片获取失败[{name}]: {e}")
    return None


class POIDetailResponse(BaseModel):
    """POI详情响应"""
    success: bool
    message: str
    data: Optional[dict] = None


@router.get(
    "/detail/{poi_id}",
    response_model=POIDetailResponse,
    summary="获取POI详情",
    description="根据POI ID获取详细信息,包括图片"
)
async def get_poi_detail(poi_id: str):
    """
    获取POI详情
    
    Args:
        poi_id: POI ID
        
    Returns:
        POI详情响应
    """
    try:
        amap_service = get_amap_service()
        
        # 调用高德地图POI详情API
        result = amap_service.get_poi_detail(poi_id)
        
        return POIDetailResponse(
            success=True,
            message="获取POI详情成功",
            data=result
        )
        
    except Exception as e:
        print(f"❌ 获取POI详情失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"获取POI详情失败: {str(e)}"
        )


@router.get(
    "/search",
    summary="搜索POI",
    description="根据关键词搜索POI"
)
async def search_poi(keywords: str, city: str = "北京"):
    """
    搜索POI

    Args:
        keywords: 搜索关键词
        city: 城市名称

    Returns:
        搜索结果
    """
    try:
        amap_service = get_amap_service()
        result = amap_service.search_poi(keywords, city)

        return {
            "success": True,
            "message": "搜索成功",
            "data": result
        }

    except Exception as e:
        print(f"❌ 搜索POI失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"搜索POI失败: {str(e)}"
        )


@router.get(
    "/photo",
    summary="获取景点图片",
    description="根据景点名称从Unsplash获取图片"
)
async def get_attraction_photo(name: str):
    """
    获取景点图片

    Args:
        name: 景点名称

    Returns:
        图片URL
    """
    try:
        # 1. 命中缓存直接返回
        if name in _photo_cache:
            return {
                "success": True,
                "message": "获取图片成功(缓存)",
                "data": {"name": name, "photo_url": _photo_cache[name]},
            }

        # 2. 优先用高德 POI 实景图（国内稳定）
        photo_url = _amap_photo_url(name)

        # 3. 高德没有再回落到 Unsplash
        if not photo_url:
            unsplash_service = get_unsplash_service()
            photo_url = unsplash_service.get_photo_url(f"{name} China landmark")
            if not photo_url:
                photo_url = unsplash_service.get_photo_url(name)

        # 4. 成功拿到才缓存（失败的允许下次重试）
        if photo_url:
            _photo_cache[name] = photo_url

        return {
            "success": True,
            "message": "获取图片成功",
            "data": {
                "name": name,
                "photo_url": photo_url
            }
        }

    except Exception as e:
        print(f"❌ 获取景点图片失败: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"获取景点图片失败: {str(e)}"
        )

