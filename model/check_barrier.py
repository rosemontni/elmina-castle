"""Run with Blender -b --factory-startup --python-exit-code 1 -P model/check_barrier.py."""
import sys
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(root), str(root/'survey')]
from measure import ray
from environment import FLOOR, POSTS, POST_HEIGHT

# Observed base centre and cap centre (x,y,u,v) in 600 x 452 photo previews.
pairs={'F':[(43,376,23,324),(316,379,319,327)],'B':[(332,444,337,388)],'BL':[(52,228,40,187),(28,263,13,220),(155,366,144,315),(565,387,590,338)],'FL':[(67,206,58,163),(25,240,13,193),(60,324,47,273),(446,346,465,300),(559,270,580,231),(538,236,556,200)],'FR':[(53,239,34,199),(32,279,9,235),(171,368,153,320)]}

def observations():
    for view, samples in pairs.items():
        for x,y,u,v in samples:
            eye, direction = ray(view, 2*x, 2*y)
            base = eye+direction*((FLOOR-eye[2])/direction[2])
            eye, d = ray(view, 2*u, 2*v)
            # Closest point on cap ray to the vertical axis through the base.
            cap = eye + d * ((base[:2]-eye[:2])@d[:2])/(d[:2]@d[:2])
            yield view, base[:2], cap[2]-FLOOR


if __name__ == '__main__':
    heights = []
    matched = set()
    for view, xy, h in observations():
        distances = np.linalg.norm(np.asarray(POSTS)-xy,axis=1)
        index = distances.argmin()
        print(view,index,xy.round(2),round(h,3))
        assert distances[index]<.20 and abs(h-POST_HEIGHT)<.10
        matched.add(index)
        heights.append(h)
    # The twelfth base is visible in FR, but its cap is outside the frame.
    eye, d = ray('FR',1180,684)
    base = eye+d*((FLOOR-eye[2])/d[2])
    assert np.linalg.norm(base[:2]-POSTS[4]) < .20
    matched.add(4)
    print('Median height',np.median(heights),'positions checked',len(matched))
    assert abs(np.median(heights)-POST_HEIGHT)<.025
    assert len(matched)==12 and len(POSTS)==12


