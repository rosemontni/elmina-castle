"""Supplementary carvings for the entrance, in components.py local coordinates."""
from math import cos, pi
from components import Parts


def keystone():
    # The narrow vertical key widens into a little foot above the arch.
    m = Parts()
    side = [(.045,.853),(.045,.877),(.034,.89),(.033,.981),(.047,.996)]
    m.profile(side+[(-x,z) for x,z in reversed(side)],-.319,.025)
    m.box(0,-.324,.854,.101,.026,.018)
    m.box(0,-.325,.977,.092,.028,.017)
    return m.finish('Portal | carved keystone',.003)


def crown_band():
    m = Parts()
    # Undulating lower edge and a shallow rope moulding across the shelf.
    lower = [(i*.005,.461+.014*cos(i*pi/16)) for i in range(-40,41)]
    upper = [(x,z+.031) for x,z in reversed(lower)]
    m.profile(lower+upper,-.126,.041)
    m.box(0,-.113,.433,.391,.037,.022)
    m.box(0,-.131,.068,1.126,.057,.021)
    for s in (-1,1):
        m.box(s*.268,-.11,.455,.133,.073,.032)
        m.box(s*.268,-.108,.081,.132,.08,.023)
    return m.finish('Portal | scalloped crown and capitals',.003)

