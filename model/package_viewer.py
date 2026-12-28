"""Rebuild Castle.html from the project's local Three.js viewer and GLB."""
from pathlib import Path
from base64 import b64encode
import json

root=Path(__file__).resolve().parent.parent
web=root/'web'
names=['three.module.min.js','BufferGeometryUtils.js','OrbitControls.js','GLTFLoader.js','relief.js']
def local_imports(text):
    for name in names:
        text=text.replace("'./"+name+"'", "'castle/"+name+"'")
    return text

def uri(kind,data):
    return 'data:'+kind+';base64,'+b64encode(data).decode('ascii')

imports={'castle/'+name:uri('text/javascript',local_imports((web/name).read_text(encoding='utf8')).encode())
         for name in names}
html=local_imports((web/'index.html').read_text(encoding='utf8'))
# Keep the offline navigation graph in lockstep with the inspection register.
if 'const INLINE_SPACES_DATA =' in html:
    atlas=json.loads((root/'model/audit/spaces.json').read_text(encoding='utf8'))
    lines=html.splitlines()
    for i,line in enumerate(lines):
        if line.strip().startswith('const INLINE_SPACES_DATA ='):
            lines[i]='    const INLINE_SPACES_DATA = '+json.dumps(atlas).replace('<',r'\u003c')+';'
    html='\n'.join(lines)
    html=html.replace('Corresponding route on the historic plan.', 'No confirmed match in the survey.')
html=html.replace("<script>if (top === self) location.replace('../index.html#sculpture-3d');</script>\n",'')
assert html.count("'./castle.glb'")==1 and '<script type="module">' in html
html=html.replace("'./castle.glb'",json.dumps(uri('model/gltf-binary',(web/'castle.glb').read_bytes())))
mapping='<script type="importmap">'+json.dumps({'imports':imports})+'</script>'
html=html.replace('<script type="module">',mapping+'\n  <script type="module">',1)
(root/'Castle.html').write_text(html,encoding='utf8')
print('Castle.html',len(html),'characters')
