import os
from dotenv import load_dotenv
load_dotenv()
from datetime import datetime, timedelta
from typing import List, Optional, Literal, Dict, Any
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from ..nlp.scene_schema import Scene
from .telegram_routes import router as telegram_router
from .sheets_routes import router as sheets_router
from ..nlp.prompt_builder import build_prompts
from PIL import Image
import io, tempfile
import unicodedata, re

app = FastAPI(title="Creative Trends MVP (Local Demo)")

# Подключаем маршруты
app.include_router(telegram_router)
app.include_router(sheets_router)

def _sanitize_prompt(text: str|None) -> str:
    if not text: return ""
    t = unicodedata.normalize("NFKD", text)
    t = t.replace("—","-").replace("–","-").replace("−","-")
    t = re.sub(r"[^\x00-\x7F]+", " ", t)
    return t.strip()

Category = Literal["fashion","home","beauty"]

class FeedItem(BaseModel):
    id: str; category: Category; media_type: Literal["image","video"]; media_url: str; post_url: str
    title: str; short_desc: str; visual_elements: List[str]; views: int; likes: int; comments: int; posted_at: str; source_channel: str

CHANNELS={"fashion":["burimovasasha","rogov24","zarina_brand","limeofficial","ekonika"],
         "home":["casacozy","homiesapiens","home_where","objectdesigner"],
         "beauty":["goldapple_ru","glamguruu","marietells","sofikshenzdes","writeforfriends"]}

def _mk_item(cat,ch,i,views)->FeedItem:
    return FeedItem(id=f"{cat}_{ch}_{i}", category=cat, media_type="image",
        media_url=f"https://picsum.photos/seed/{cat}-{ch}-{i}/640/854",
        post_url=f"https://t.me/{ch}/{100+i}", title=f"{cat.title()} pick {i}",
        short_desc="Trending creative from Telegram", visual_elements=["clean backdrop","soft daylight","3/4 view"],
        views=views, likes=int(views*0.05), comments=int(views*0.01),
        posted_at=(datetime.utcnow()-timedelta(hours=i)).isoformat()+"Z", source_channel=ch)

DEMO_FEED=[]
for cat,chs in CHANNELS.items():
    for ch in chs:
        for i in range(1,5):
            DEMO_FEED.append(_mk_item(cat,ch,i,12000-i*500))

def _default_scene(cat: Category)->Scene:
    base={"product":{"class":"{{product.class}}","attributes":{"color":"{{product.color}}","material":"{{material}}","brand_logo_present":False}},
          "effects":{"aggressiveness":1,"grain":"none","retouch":"subtle"},
          "output":{"aspect_ratio":"3:4","resolution":"1536x2048","seed":12345},
          "safety":{"no_celebs":True,"no_logos":True,"brand_logo_visibility":"do_not_cover_if_present","nsfw":"block"}}
    if cat=="fashion":
        return Scene(category=cat, setting={"mood":"urban ease","environment":"clean street/studio","palette":["beige","gray","white"],"time_of_day":"daylight"},
                     composition={"framing":"mid_shot","angle":"3/4","negative_space":"top 20%","rule_of_thirds":True,"text_safe_zones":["top"]},
                     camera={"focal_style":"product crisp","lighting":"soft daylight","depth_of_field":"shallow"}, **base)
    if cat=="beauty":
        return Scene(category=cat, setting={"mood":"clean editorial","environment":"satin gradient","palette":["pastels"],"time_of_day":"studio"},
                     composition={"framing":"still_life","angle":"top/45°","negative_space":"edges","rule_of_thirds":True,"text_safe_zones":["bottom"]},
                     camera={"focal_style":"macro","lighting":"softbox","depth_of_field":"shallow"}, **base)
    return Scene(category=cat, setting={"mood":"cozy","environment":"scandi living corner","palette":["warm neutrals"],"time_of_day":"day"},
                 composition={"framing":"still_life","angle":"eye-level","negative_space":"right 20%","rule_of_thirds":True,"text_safe_zones":["top-right"]},
                 camera={"focal_style":"product crisp","lighting":"natural side light","depth_of_field":"shallow"}, **base)

@app.get("/feed")
def get_feed(category: Category, min_views:int=10000, date:Optional[str]=None, page:int=1):
    items=[x for x in DEMO_FEED if x.category==category and x.views>=min_views]; lowered=False
    if len(items)<12 and min_views>8000:
        lowered=True; items=[x for x in DEMO_FEED if x.category==category and x.views>=8000]
    items.sort(key=lambda x:(-x.views, -(x.likes+x.comments)/max(1,x.views)))
    page_size=12; start=(page-1)*page_size; result=items[start:start+page_size]
    return {"items":result,"lowered_threshold":lowered,"total":len(items)}

class PromptReq(BaseModel): feed_item_id: str

@app.post("/prompts/generate")
def gen_prompts(req: PromptReq):
    item=next((x for x in DEMO_FEED if x.id==req.feed_item_id), None)
    if not item: raise HTTPException(404,"feed_item not found")
    scene=_default_scene(item.category); scene.product["class"]="{{product.class}}"
    scene.product["attributes"]["color"]="{{product.color}}"; scene.product["attributes"]["material"]="{{material}}"
    prompt_ready, prompt_template, negative=build_prompts(scene)
    return {"prompt_ready":prompt_ready,"prompt_template":prompt_template,"negative_prompt":negative,"scene_json":scene.model_dump()}

@app.post("/creative/generate")
async def creative_generate(
    image_file: Optional[UploadFile] = File(None),
    prompt: Optional[str] = Form(None)
):
    print(f"DEBUG: image_file={image_file}, prompt={prompt}")
    
    if os.getenv("DEMO_MODE","1") == "1":
        return {"variants":[
            {"url":"https://picsum.photos/seed/variant1/768/1024"},
            {"url":"https://picsum.photos/seed/variant2/768/1024"},
            {"url":"https://picsum.photos/seed/variant3/768/1024"},
        ], "seed": 12345, "provider":"demo"}

    if image_file is None:
        raise HTTPException(400, "image_file is required when DEMO_MODE=0")

    try:
        import fal_client
        img_urls = []

        data = await image_file.read()
        mime = (image_file.content_type or "").lower()
        fname = (image_file.filename or "").lower()

        # Конвертируем WEBP -> PNG
        if "webp" in mime or fname.endswith(".webp"):
            img = Image.open(io.BytesIO(data)).convert("RGB")
            with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
                img.save(tmp, format="PNG")
                tmp.flush()
                img_urls.append(fal_client.upload_file(tmp.name))
        else:
            ext = os.path.splitext(fname)[1] or ".png"
            with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
                tmp.write(data); tmp.flush()
                img_urls.append(fal_client.upload_file(tmp.name))

        # Очищаем prompt от не-ASCII символов
        safe_prompt = _sanitize_prompt(prompt) or "clean product on backdrop -ar 3:4"
        safe_prompt = safe_prompt.encode("ascii", "ignore").decode()
        print(f"DEBUG: Calling FAL with prompt: {safe_prompt}")

        res = fal_client.subscribe(
            "fal-ai/nano-banana/edit",
            arguments={
                "prompt": safe_prompt,
                "image_urls": img_urls,
                "num_images": 3,
                "output_format": "jpeg"
            },
            with_logs=False
        )
        return {"variants":[{"url":x["url"]} for x in res.get("images",[])], "seed": 12345, "provider":"fal-ai"}
    except Exception as e:
        print(f"ERROR in creative_generate: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(500, f"generation failed: {e}")

@app.get("/", response_class=HTMLResponse)
def ui():
    return """<!doctype html><meta charset="utf-8"><title>Demo</title>
<style>body{font-family:system-ui;margin:16px} .g{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.c{border:1px solid #ddd;border-radius:8px;overflow:hidden} .btn{padding:6px 10px;border:1px solid #111;background:#111;color:#fff;border-radius:6px;cursor:pointer}
.small{color:#666;font-size:12px} textarea{width:100%;height:90px;margin-top:6px}</style>
<h2>Подборка</h2>
<select id=cat><option>home</option><option>fashion</option><option>beauty</option></select>
<button class=btn onclick="loadRealFeed()">Загрузить</button> <a href=/docs>docs</a>
<div id=feed class=g style="margin-top:10px"></div>
<h3 style="margin-top:18px">Генерация</h3>
<label class=small>Prompt</label><textarea id=prompt></textarea>
<label class=small>Template</label><textarea id=template></textarea>
<label class=small>Negative</label><textarea id=negative></textarea>
<input id=file type=file accept="image/*" style="margin:8px 0">
<button class=btn onclick="gen()">Сгенерировать</button>
<div id=vars class=g style="margin-top:10px"></div>
<script>
async function loadFeed(){const cat=document.getElementById('cat').value;
  const d=await (await fetch(`/feed?category=${cat}&min_views=10000&page=1`)).json();
  const root=document.getElementById('feed'); root.innerHTML='';
  (d.items||[]).forEach(it=>{const el=document.createElement('div'); el.className='c';
    el.innerHTML=`<img src="${it.media_url}" style="width:100%;aspect-ratio:3/4;object-fit:cover">
    <div style="padding:8px"><b>${it.title}</b><div class=small>${it.visual_elements.join(" • ")}</div>
    <div class=small>👁 ${it.views} ❤️ ${it.likes} �� ${it.comments}</div>
    <div style="margin-top:6px"><button class=btn onclick="p('${it.id}')">Промпт</button>
    <a class=btn style="background:#fff;color:#111" target=_blank href="${it.post_url}">Пост</a></div></div>`; root.appendChild(el);});}
async function p(id){const d=await (await fetch('/prompts/generate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({feed_item_id:id})})).json();
  prompt.value=d.prompt_ready||''; template.value=d.prompt_template||''; negative.value=d.negative_prompt||''; window.scrollTo({top:document.body.scrollHeight,behavior:'smooth'});}
async function gen(){const fd=new FormData(); const f=file.files[0]; if(f) fd.append('image_file',f);
  if(prompt.value) fd.append('prompt',prompt.value);
  const d=await (await fetch('/creative/generate',{method:'POST',body:fd})).json();
  const root=document.getElementById('vars'); root.innerHTML='';
  (d.variants||[]).forEach(v=>{const el=document.createElement('div'); el.className='c';
    el.innerHTML=`<img src="${v.url}" style="width:100%;aspect-ratio:3/4;object-fit:cover">`; root.appendChild(el);});}
loadFeed();

function loadRealFeed() {
    console.log('loadRealFeed called');
    const grid = document.getElementById('grid');
    console.log('Grid element:', grid);
    if (!grid) {
        console.error('Grid element not found!');
        return;
    }
    console.log('Grid element found, proceeding...');
    
    // Ждем загрузки DOM
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', loadRealFeed);
        return;
    }
    
    const category = document.getElementById('cat').value;
    console.log('Loading real data for category:', category);
    fetch(`/telegram/channels/${category}`)
        .then(r => r.json())
        .then(data => {
            console.log('Received data:', data);
            const grid = document.getElementById('grid');
            if (!grid) {
                console.error('Grid element not found');
                return;
            }
            grid.innerHTML = '';
            if (data.posts && data.posts.length > 0) {
                data.posts.forEach(post => {
                    const card = document.createElement('div');
                    card.className = 'c';
                    card.innerHTML = `
                        <img src="${post.media_url || 'https://via.placeholder.com/400x600'}" style="width:100%;height:200px;object-fit:cover">
                        <div style="padding:8px">
                            <div style="font-weight:bold">${post.text ? post.text.substring(0,50) + '...' : 'No text'}</div>
                            <div class="small">${post.views || 0} просмотров • ${post.likes || 0} лайков</div>
                            <button class="btn" onclick="genPrompts('${post.id}')">Промпт</button>
                        </div>
                    `;
                    grid.appendChild(card);
                });
            } else {
                grid.innerHTML = '<div style="text-align:center;padding:20px">Нет постов для этой категории</div>';
            }
        })
        .catch(e => {
            console.error('Ошибка загрузки:', e);
            document.getElementById('grid').innerHTML = '<div style="text-align:center;padding:20px">Ошибка загрузки данных</div>';
        });
}
</script>
<div id="grid" class="g"></div>"""
