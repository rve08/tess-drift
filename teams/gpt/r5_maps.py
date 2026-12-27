"""Show image of missing light and the baseline in the same detector coordinates."""
from r5_data import *
from xml.etree import ElementTree as ET
out=['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="385" viewBox="0 0 1040 385"><title>TESS target pixel checks</title><rect width="100%" height="100%" fill="white"/><g font-family="Segoe UI,Arial,sans-serif" fill="#192d49">']
for i,key in enumerate(['32000625_61','396486931_26']):
    z=np.load(root/('diff_'+key+'_p.npz'))
    out.append(f'<text x="{28+514*i}" y="29" font-size="19" font-weight="650">TIC {key.split("_")[0]}   /   Sector {key.split("_")[1]}</text>')
    for j,k in enumerate(['reference','image']):
        left=28+i*514+j*246
        out.append(f'<text x="{left}" y="57" font-size="15">{["Outside eclipse","Primary light loss"][j]}</text>')
        image=z[k]
        for (y,x),v in np.ndenumerate(image):
            w=np.sqrt(np.clip(v/image.max(),0,1))
            c=tuple(int(a+(b-a)*w) for a,b in zip((14,32,63),(255,236,163)))
            out.append(f'<rect x="{left+20*x}" y="{72+(10-y)*20}" width="20" height="20" stroke="#293b55" stroke-width=".45" fill="rgb{c}"/>')
        def xy(col):
            x,y=z[col];return left+10+20*x,282-20*y
        x,y=xy('target')
        out.append(f'<circle cx="{x}" cy="{y}" r="9" stroke="#0bdcdf" stroke-width="2.5" fill="none"/>')
        if i:
            x,y=xy('neighbor')
            out.append(f'<circle cx="{x}" cy="{y}" r="9" stroke="#ff6785" stroke-width="2.5" fill="none"/>')
        if j:
            x,y=xy('center')
            out.append(f'<path d="M{x-5},{y}h10 M{x},{y-5}v10" stroke="#18284e" stroke-width="2.5"/>')
out.append('<text x="28" y="326" font-size="15">Cyan marks the target. Pink marks TIC 396486930. The cross shows the fitted centre of the primary loss.</text><text x="28" y="353" font-size="15">Each 11 × 11 cutout uses its own square-root intensity scale. Neither subarcsecond pair can be separated here.</text></g></svg>')
doc=''.join(out)
ET.fromstring(doc)
(base/'r5_pixels.svg').write_text(doc,encoding='utf-8')
