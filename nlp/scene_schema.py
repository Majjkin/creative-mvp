from pydantic import BaseModel
from typing import Literal, Dict, Any
Category = Literal["fashion","beauty","home"]
class Scene(BaseModel):
    category: Category
    product: Dict[str, Any]
    setting: Dict[str, Any]
    composition: Dict[str, Any]
    camera: Dict[str, Any]
    effects: Dict[str, Any]
    output: Dict[str, Any]
    safety: Dict[str, Any]
NEGATIVE_DEFAULT = "text, watermark, brand logos, celebrity faces, nsfw, over-saturation, harsh HDR"
