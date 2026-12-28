"""Camera presets for the project launcher, Cycles exports and validation."""
GROUPS = (
    ('桥下汇流区与下游', ('W','W2','W3','X','X2','X3','Y','Y2','Y3','Z','J','B2','B','R')),
    ('水工建筑与机械', ('D','D2','D3','D4','O','O2','O3','O4','C','Q','K','T','E','P')),
    ('全景、闸室和上游', ('A','F','G','H','L','M','N','I','S','U','V','V2')),
)
CODES = tuple(code for _, keys in GROUPS for code in keys)
assert len(set(CODES)) == len(CODES) == 40
PORTRAIT = {'W','W3','X2','Y','Y2','O2','O3','O4','D2','B2','D3'}
MIST = {'A':966,'B':455,'F':1140,'G':1330,'I':295,'J':290,'L':365,'O':58,
        'S':495,'U':325,'V':246,'W':365,'W2':345,'W3':14,'D4':173,'X3':443,'Y3':515,'X':258,'Y':780,'Y2':840,'Z':250,
        'V2':222,'X2':650,'O2':40,'O3':93,'O4':60,'D2':143,'B2':64,'D3':196}

# Only these close-ups place most of the subject in deep shade.
EXPOSURE={'C':1.09,'Q':1.20,'K':.41,'T':1.38}

def dimensions(code, long_side=2160):
    if code in PORTRAIT:
        return round(long_side*.75),long_side
    return long_side,int(long_side*{'W2':.75,'Y3':.75,'D4':.75,'X3':.75,'E':.53,'F':406/720,'Z':9/16}.get(code,2/3))

def lookup(scenes, code):
    if code not in CODES:
        raise ValueError('没有这个机位 ' + code)
    which={'E':'02 ','P':'03 '}.get(code,'01 ')
    scene=next(s for s in scenes if s.name.startswith(which))
    cam=next(o for o in scene.objects if o.type=='CAMERA' and o.name.startswith(code+' '))
    return scene,cam

def apply(scene, camera, code, width=2160):
    scene.camera=camera
    scene.render.resolution_x,scene.render.resolution_y=dimensions(code,width)
    scene.render.resolution_percentage=100
    if code not in ('E','P') and scene.world:
        scene.world.mist_settings.start=MIST.get(code,33)
        # Preserve the user's base EV even if switching directly between two
        # backlit details. Keep the same key for files saved in the T preset.
        key='_madao_exposure_before_T'
        if code in EXPOSURE:
            if key not in scene:scene[key]=scene.view_settings.exposure
            scene.view_settings.exposure=scene[key]+EXPOSURE[code]
        elif key in scene:
            scene.view_settings.exposure=scene[key]
            del scene[key]

