from .scene_schema import Scene, NEGATIVE_DEFAULT
def build_prompts(scene: Scene):
    tpl=("Scene: {category}; Product: {product_class}, {product_color}, {material}; "
         "Setting: {environment}, mood {mood}, palette {palette}; "
         "Composition: {framing}, angle {angle}, negative space {neg_space}; "
         "Camera/light: {lighting}, DoF {dof}; Output: {aspect_ratio}, {resolution}; Effects: {aggr}")
    p=scene; prod=p.product.get("attributes",{}); comp=p.composition; cam=p.camera; eff=p.effects; out=p.output; setg=p.setting
    prompt_template=tpl.format(category=p.category, product_class=p.product.get("class","{{product.class}}"),
        product_color=prod.get("color","{{product.color}}"), material=prod.get("material","{{material}}"),
        environment=setg.get("environment","{{setting.environment}}"), mood=setg.get("mood","{{setting.mood}}"),
        palette=",".join(setg.get("palette",["{{setting.palette}}"])), framing=comp.get("framing","{{composition.framing}}"),
        angle=comp.get("angle","{{composition.angle}}"), neg_space=comp.get("negative_space","{{composition.negative_space}}"),
        lighting=cam.get("lighting","{{camera.lighting}}"), dof=cam.get("depth_of_field","{{camera.dof}}"),
        aspect_ratio=out.get("aspect_ratio","{{aspect_ratio}}"), resolution=out.get("resolution","{{resolution}}"),
        aggr=eff.get("aggressiveness","{{effects.aggr}}"))
    prompt_ready=(f"Minimalist {p.product.get('class','product')} in {prod.get('color','neutral')} {prod.get('material','material')}, "
                  f"{setg.get('environment','clean backdrop')}, mood {setg.get('mood','balanced')}, "
                  f"{comp.get('framing','still_life')}, angle {comp.get('angle','3/4 view')}, "
                  f"lighting {cam.get('lighting','soft daylight')}, DoF {cam.get('depth_of_field','shallow')} —ar {out.get('aspect_ratio','3:4')}")
    return prompt_ready, prompt_template, NEGATIVE_DEFAULT
